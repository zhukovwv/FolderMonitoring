from fastapi.testclient import TestClient

from src.infrastructure.database import FileRecord, insert_file_record
from src.infrastructure.queue_manager import file_queue
from src.infrastructure.worker import FileWorker
from src.main import app


def test_full_pipeline(tmp_path):
    file_path = tmp_path / "test_1.txt"
    file_path.write_text("hello world\nthis is a test\n")

    class FakeHandler:
        def mark_done(self, path):
            pass

    insert_file_record(str(file_path))
    file_queue.put(str(file_path))

    worker = FileWorker(file_queue, FakeHandler())
    worker.start()

    file_queue.join()

    from src.infrastructure.database import SessionLocal

    db = SessionLocal()
    record = db.query(FileRecord).filter_by(path=str(file_path)).first()

    assert record is not None
    assert record.status == "OK"
    assert record.lines == 2
    assert record.words == 6
    assert record.error is None

    client = TestClient(app)

    stats = client.get("/stats").json()
    assert stats["ok"] >= 1

    files = client.get("/files").json()
    assert any(f["path"] == str(file_path) for f in files)

    worker.stop()
