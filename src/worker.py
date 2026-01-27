import time
import threading
from queue import Queue

from logger import log_event
from settings import RETRY_DELAYS
from database import update_file_record


class FileWorker:
    def __init__(self, queue: Queue):
        self.queue = queue
        self.thread = threading.Thread(target=self.run, daemon=True, name="FileWorker")

    def start(self):
        self.thread.start()

    def process_file(self, path: str):
        attempts = len(RETRY_DELAYS) + 1

        for attempt in range(1, attempts + 1):
            try:
                log_event(
                    "processing",
                    message=f"Processing attempt {attempt}",
                    path=path,
                    status="IN_PROGRESS",
                )

                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()

                lines_count = content.count("\n") + (1 if content else 0)
                words_count = len(content.split())

                log_event(
                    "processed",
                    message="File processed successfully",
                    path=path,
                    status="OK",
                )

                return {
                    "status": "OK",
                    "lines": lines_count,
                    "words": words_count,
                    "error": None,
                }

            except Exception as e:
                error_msg = str(e)

                if attempt <= len(RETRY_DELAYS):
                    delay = RETRY_DELAYS[attempt - 1]
                    log_event(
                        "retry",
                        message=f"Processing failed, retrying in {delay}s",
                        path=path,
                        status="RETRY",
                        error=error_msg,
                    )
                    time.sleep(delay)
                else:
                    log_event(
                        "failed",
                        message="File processing failed after retries",
                        path=path,
                        status="FAILED",
                        error=error_msg,
                    )
                    return {
                        "status": "FAILED",
                        "lines": 0,
                        "words": 0,
                        "error": error_msg,
                    }

    def run(self):
        while True:
            path = self.queue.get()
            try:
                result = self.process_file(path)

                update_file_record(
                    path=path,
                    status=result["status"],
                    lines=result["lines"],
                    words=result["words"],
                    error=result["error"],
                )

            finally:
                self.queue.task_done()
