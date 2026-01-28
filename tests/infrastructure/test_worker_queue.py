import time
from queue import Queue

from src.infrastructure.worker import FileWorker


class DummyEventHandler:
    def mark_done(self, path):
        pass


def test_worker_processes_queue(monkeypatch):
    test_queue = Queue()
    dummy_handler = DummyEventHandler()

    processed_paths = []
    db_updates = []

    def fake_process_file(path):
        processed_paths.append(path)
        return {
            "status": "OK",
            "lines": 10,
            "words": 100,
            "error": None,
        }

    def fake_update_file_record(path, status, lines, words, error):
        db_updates.append(
            {
                "path": path,
                "status": status,
                "lines": lines,
                "words": words,
                "error": error,
            }
        )

    monkeypatch.setattr("src.infrastructure.worker.process_file", fake_process_file)
    monkeypatch.setattr("src.infrastructure.worker.update_file_record", fake_update_file_record)

    worker = FileWorker(test_queue, dummy_handler)
    worker.start()

    test_queue.put("test_file.txt")

    time.sleep(0.2)

    assert processed_paths == ["test_file.txt"]
    assert len(db_updates) == 1
    assert db_updates[0]["status"] == "OK"
    assert test_queue.empty()
