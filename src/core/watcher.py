import os
import re
import time
import threading
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from src.config.logger import log_event
from src.config.settings import WATCH_PATH, FILE_PATTERN, STABILIZE_WAIT_SECONDS
from src.infrastructure.queue_manager import file_queue
from src.infrastructure.database import insert_file_record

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

    log_event("detected", "File detected", path)

    def stabilize():
        if wait_for_stable_size(path):
            file_queue.put(path)
            insert_file_record(path)
            log_event("queued", "File queued", path, "QUEUED")
        else:
            log_event("skipped", "File unstable", path, "FAILED")

    threading.Thread(target=stabilize, daemon=True).start()


class TestFileHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            handle_new_file(event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            handle_new_file(event.dest_path)


def start_watcher():
    os.makedirs(WATCH_PATH, exist_ok=True)
    observer = Observer()
    observer.schedule(TestFileHandler(), WATCH_PATH, recursive=False)
    observer.start()
    log_event("watcher_started", "Watcher started", WATCH_PATH, "OK")
    return observer
