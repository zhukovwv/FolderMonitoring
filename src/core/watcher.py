import os
import time
import threading
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from config.settings import FILE_PATTERN
from src.config.logger import log_event




class FileEventHandler(FileSystemEventHandler):
    def __init__(self, queue):
        self.queue = queue
        self.processing_files = set()
        self.lock = threading.Lock()

    def on_created(self, event):
        if not event.is_directory:
            self._handle_event(event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            self._handle_event(event.dest_path)

    def _handle_event(self, path):
        filename = os.path.basename(path)

        if not FILE_PATTERN.match(filename):
            return

        log_event("detected", "File detected", path=path)

        # 🔒 Защита от дублей
        with self.lock:
            if path in self.processing_files:
                return
            self.processing_files.add(path)

        # 📏 Стабилизация файла
        if not self._wait_for_stable_size(path):
            log_event("failed", "File size not stable", path=path, status="FAILED")
            with self.lock:
                self.processing_files.discard(path)
            return

        self.queue.put(path)
        log_event("queued", "File added to queue", path=path, status="QUEUED")

    def _wait_for_stable_size(self, path, wait_time=2):
        try:
            size1 = os.path.getsize(path)
            time.sleep(wait_time)
            size2 = os.path.getsize(path)
            return size1 == size2
        except OSError as e:
            log_event("error", "Error checking file size", path=path, error=str(e), level="error")
            return False

    def mark_done(self, path):
        """Вызывается worker'ом после обработки файла"""
        with self.lock:
            self.processing_files.discard(path)


class FolderWatcher:
    def __init__(self, path, handler: FileEventHandler):
        self.observer = Observer()
        self.path = path
        self.handler = handler

    def start(self):
        log_event("watcher_start", f"Watching folder: {self.path}")
        self.observer.schedule(self.handler, self.path, recursive=False)
        self.observer.start()

    def stop(self):
        log_event("watcher_stop", "Stopping folder watcher")
        self.observer.stop()
        self.observer.join()
        log_event("watcher_stop", "Folder watcher stopped")
