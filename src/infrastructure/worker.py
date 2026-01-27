import threading
from core.processor import process_file
from infrastructure.database import update_file_record
from infrastructure.queue_manager import file_queue
from config.logger import log_event


class FileWorker:
    def __init__(self):
        self.thread = threading.Thread(target=self.run, daemon=True, name="FileWorker")

    def start(self):
        self.thread.start()

    def run(self):
        while True:
            path = file_queue.get()
            try:
                result = process_file(path)
                update_file_record(path, result["status"], result["lines"], result["words"], result["error"])
            except Exception as e:
                log_event("worker_error", "Worker crashed", path, "CRASH", str(e))
            finally:
                file_queue.task_done()
