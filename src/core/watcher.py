import os
import re
import threading
import time
from queue import Queue
from typing import Set

from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer

from src.config.logger import log_event
from src.config.settings import FILE_PATTERN, STABILIZE_WAIT_SECONDS


class FileEventHandler(FileSystemEventHandler):
    """
    Обработчик событий файловой системы.

    Отслеживает создание и перемещение файлов, фильтрует их по шаблону
    и добавляет в очередь на обработку после стабилизации размера файла.
    """

    def __init__(self, queue: Queue[str]) -> None:
        self.queue: Queue[str] = queue
        self.processing_files: Set[str] = set()
        self.lock = threading.Lock()

    # ---------- Watchdog events ----------

    def on_created(self, event: FileSystemEvent) -> None:
        """Вызывается при создании файла."""
        if not event.is_directory:
            self._handle_event(event.src_path)

    def on_moved(self, event: FileSystemEvent) -> None:
        """Вызывается при перемещении файла."""
        if not event.is_directory:
            self._handle_event(event.dest_path)

    # ---------- Internal logic ----------

    def _handle_event(self, path: str) -> None:
        """
        Проверяет файл и ставит его в очередь, если он соответствует требованиям.
        """
        filename = os.path.basename(path)

        if not re.match(FILE_PATTERN, filename):
            return

        log_event("detected", "File detected", path=path, status="NEW", level="info")

        with self.lock:
            if path in self.processing_files:
                return
            self.processing_files.add(path)

        if not self._wait_for_stable_size(path):
            log_event("failed", "File size not stable", path=path, status="FAILED", level="warning")
            with self.lock:
                self.processing_files.discard(path)
            return

        self.queue.put(path)
        log_event("queued", "File queued for processing", path=path, status="QUEUED", level="info")

    def _wait_for_stable_size(self, path: str, wait_time: int = STABILIZE_WAIT_SECONDS) -> bool:
        """
        Проверяет, что размер файла не меняется в течение wait_time секунд.

        Это защита от обработки "недописанных" файлов.
        """
        try:
            size1 = os.path.getsize(path)
            time.sleep(wait_time)
            size2 = os.path.getsize(path)
            return size1 == size2
        except OSError as exc:
            log_event("error", "Error checking file size", path=path, error=str(exc), level="error")
            return False

    def mark_done(self, path: str) -> None:
        """
        Удаляет файл из списка обрабатываемых (вызывается worker'ом).
        """
        with self.lock:
            self.processing_files.discard(path)


class FolderWatcher:
    """
    Управляет watchdog-наблюдателем за директорией.
    """

    def __init__(self, path: str, handler: FileEventHandler) -> None:
        self.path: str = path
        self.handler: FileEventHandler = handler
        self.observer: Observer = Observer()

    def start(self) -> None:
        """Запускает наблюдение за папкой."""
        log_event("watcher_start", f"Watching folder: {self.path}", level="info")
        self.observer.schedule(self.handler, self.path, recursive=False)
        self.observer.start()

    def stop(self) -> None:
        """Останавливает наблюдение."""
        log_event("watcher_stop", "Stopping folder watcher", level="info")
        self.observer.stop()
        self.observer.join()
        log_event("watcher_stop", "Folder watcher stopped", level="info")
