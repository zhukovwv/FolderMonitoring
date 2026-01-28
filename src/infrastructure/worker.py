import threading
from queue import Empty

from src.config.logger import log_event
from src.core.processor import process_file
from src.infrastructure.database import update_file_record


class FileWorker:
    def __init__(self, queue, event_handler):
        self.queue = queue
        self.event_handler = event_handler
        self.stop_event = threading.Event()
        self.thread = threading.Thread(target=self.run, daemon=True, name="FileWorker")

    def start(self):
        log_event("worker_start", "Worker thread started")
        self.thread.start()

    def stop(self):
        log_event("worker_stop", "Worker stopping...")
        self.stop_event.set()
        self.thread.join(timeout=5)
        log_event("worker_stop", "Worker stopped")

    def run(self):
        while not self.stop_event.is_set():
            try:
                path = self.queue.get(timeout=1)
            except Empty:
                continue

            log_event("processing", "Processing file", path=path)

            try:
                result = process_file(path)

                update_file_record(
                    path,
                    result["status"],
                    result["lines"],
                    result["words"],
                    result["error"],
                )

                log_event("processed", "File processed", path=path, status=result["status"])

            except Exception as e:
                log_event("failed", "Unhandled worker error", path=path, error=str(e), level="error")

            finally:
                self.queue.task_done()
                self.event_handler.mark_done(path)
