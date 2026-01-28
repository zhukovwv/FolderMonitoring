import threading
from src.core.processor import process_file
from src.infrastructure.database import update_file_record
from src.infrastructure.queue_manager import file_queue
from src.config.logger import log_event


class FileWorker:
    def __init__(self, queue):
        self.queue = queue
        self.thread = threading.Thread(target=self.run, daemon=True, name="FileWorker")

    def start(self):
        self.thread.start()

    def run(self):
        while True:
            path = self.queue.get()
            try:
                result = process_file(path)
                update_file_record(path, result["status"], result["lines"], result["words"], result["error"])
            finally:
                self.queue.task_done()

