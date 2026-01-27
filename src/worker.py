import time
import threading
from queue import Queue

from logger import log_event

class FileWorker:
    def __init__(self, queue: Queue):
        self.queue = queue
        self.thread = threading.Thread(target=self.run, daemon=True)

    def start(self):
        self.thread.start()

    def run(self):
        while True:
            path = self.queue.get()  # ждём файл
            try:
                log_event("processing", message="Started file processing",
                          path=path, status="STARTED")

                time.sleep(2)

                log_event("processed", message="File processed successfully",
                          path=path, status="DONE")

            except Exception as e:
                log_event("failed", message="File processing failed",
                          path=path, status="FAILED", error=str(e))
            finally:
                self.queue.task_done()
