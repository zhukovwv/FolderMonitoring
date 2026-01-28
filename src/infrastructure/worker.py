import threading
from queue import Empty, Queue
from typing import Protocol

from src.config.logger import log_event
from src.core.processor import process_file
from src.core.types import FileProcessResult
from src.infrastructure.database import update_file_record


class EventHandlerProtocol(Protocol):
    """
    Протокол для обработчика событий watcher'а.
    Нужен, чтобы worker не зависел от конкретной реализации.
    """

    def mark_done(self, path: str) -> None: ...


class FileWorker:
    """
    Worker-поток, который последовательно обрабатывает файлы из очереди.
    """

    def __init__(self, queue: Queue[str], event_handler: EventHandlerProtocol) -> None:
        self.queue: Queue[str] = queue
        self.event_handler: EventHandlerProtocol = event_handler
        self.stop_event = threading.Event()
        self.thread = threading.Thread(
            target=self.run,
            daemon=True,
            name="FileWorker",
        )

    def start(self) -> None:
        """Запускает поток обработки."""
        log_event("worker_start", "Worker thread started", level="info")
        self.thread.start()

    def stop(self) -> None:
        """Останавливает поток обработки корректным способом."""
        log_event("worker_stop", "Worker stopping...", level="info")
        self.stop_event.set()
        self.thread.join(timeout=5)
        log_event("worker_stop", "Worker stopped", level="info")

    def run(self) -> None:
        """
        Основной цикл обработки файлов.
        Берёт путь из очереди и запускает обработку.
        """
        while not self.stop_event.is_set():
            try:
                path: str = self.queue.get(timeout=1)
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
                result: FileProcessResult = process_file(path)

                update_file_record(
                    path=path,
                    status=result["status"],
                    lines=result["lines"],
                    words=result["words"],
                    error=result["error"],
                )

                self._log_result(path, result)

            except Exception as exc:
                # Защита от неожиданных ошибок вне process_file
                log_event(
                    "failed",
                    "Unexpected worker error",
                    path=path,
                    status="FAILED",
                    error=str(exc),
                    level="critical",
                )

            finally:
                self.queue.task_done()
                self.event_handler.mark_done(path)

    @staticmethod
    def _log_result(path: str, result: FileProcessResult) -> None:
        """Логирует итог обработки файла."""
        if result["status"] == "OK":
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
                error=result["error"],
                level="error",
            )
