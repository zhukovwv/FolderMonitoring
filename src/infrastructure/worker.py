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
        log_event("worker_start", "Worker thread started", level="info")
        self.thread.start()

    def stop(self):
        log_event("worker_stop", "Worker stopping...", level="info")
        self.stop_event.set()
        self.thread.join(timeout=5)
        log_event("worker_stop", "Worker stopped", level="info")

    def run(self):
        while not self.stop_event.is_set():
            try:
                path = self.queue.get(timeout=1)
            except Empty:
                continue

            log_event(
                "processing",
                "Started processing file",
                path=path,
                status="PROCESSING",
                level="info",
            )

            try:
                data = process_file(path)

                update_file_record(
                    path=path,
                    status=data["status"],
                    lines=data["lines"],
                    words=data["words"],
                    error=data["error"],
                )

                if data["status"] == "OK":
                    log_event(
                        "processed",
                        "File processed successfully",
                        path=path,
                        status="OK",
                        level="info",
                    )
                else:
                    log_event(
                        "failed",
                        "File processing failed",
                        path=path,
                        status="FAILED",
                        error=data["error"],
                        level="error",
                    )

            except Exception as e:
                # если упало вне process_file (что маловероятно, но безопасно)
                log_event(
                    "failed",
                    "Unexpected worker error",
                    path=path,
                    status="FAILED",
                    error=str(e),
                    level="critical",
                )

            finally:
                self.queue.task_done()
                self.event_handler.mark_done(path)
