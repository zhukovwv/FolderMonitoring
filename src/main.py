import os
import re
import time
import threading
from queue import Queue

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from settings import WATCH_PATH, FILE_PATTERN, STABILIZE_WAIT_SECONDS
from logger import setup_logging, log_event
from worker import FileWorker
from database import init_db, insert_file_record

setup_logging()

file_queue = Queue()
pattern = re.compile(FILE_PATTERN)


def wait_for_stable_size(path):
    try:
        size1 = os.path.getsize(path)
        time.sleep(STABILIZE_WAIT_SECONDS)
        size2 = os.path.getsize(path)
        return size1 == size2
    except FileNotFoundError:
        return False


def handle_new_file(path):
    filename = os.path.basename(path)

    if not pattern.match(filename):
        return

    log_event("detected", message="File detected", path=path)

    def stabilize_and_queue():
        if wait_for_stable_size(path):
            file_queue.put(path)
            insert_file_record(path)
            log_event("queued", message="File added to queue",
                      path=path, status="QUEUED")
        else:
            log_event(
                "skipped_unstable",
                message="File size not stable, skipping",
                path=path,
                status="FAILED",
            )

    threading.Thread(target=stabilize_and_queue, daemon=True).start()


class TestFileHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            handle_new_file(event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            handle_new_file(event.dest_path)


def main():
    os.makedirs(WATCH_PATH, exist_ok=True)

    init_db()

    worker = FileWorker(file_queue)
    worker.start()

    event_handler = TestFileHandler()
    observer = Observer()
    observer.schedule(event_handler, WATCH_PATH, recursive=False)
    observer.start()

    log_event("watcher_started", message="Folder watcher started", path=WATCH_PATH,
              status="OK")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()

    observer.join()


if __name__ == "__main__":
    main()
