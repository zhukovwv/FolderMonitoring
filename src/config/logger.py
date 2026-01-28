import logging
from typing import Any

from src.config.settings import LOG_FILE


class ContextFilter(logging.Filter):
    """Добавляет дефолтные значения для кастомных полей логов."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.event = getattr(record, "event", "")
        record.path = getattr(record, "path", "")
        record.status = getattr(record, "status", "")
        record.error = getattr(record, "error", "")
        return True


class PrettyFormatter(logging.Formatter):
    """Форматирует лог в компактный и читаемый табличный вид."""

    def format(self, record: logging.LogRecord) -> str:
        time_part = self.formatTime(record, "%Y-%m-%d %H:%M:%S")

        level_part = f"{record.levelname:<8}"
        event_part = f"{record.event:<14}" if record.event else " " * 14

        message_part = record.getMessage()

        path_part = f" | {record.path}" if record.path else ""
        status_part = f" [{record.status}]" if record.status else ""
        error_part = f" — {record.error}" if record.error else ""

        return (
            f"[{time_part}]  "
            f"{level_part}"
            f"{event_part}"
            f"{message_part}"
            f"{path_part}"
            f"{status_part}"
            f"{error_part}"
        )


def setup_logging() -> None:
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    if logger.hasHandlers():
        logger.handlers.clear()

    formatter = PrettyFormatter()

    file_handler = logging.FileHandler(LOG_FILE)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    logger.addFilter(ContextFilter())


def log_event(
    event: str,
    message: str = "",
    path: str = "",
    status: str = "",
    error: str = "",
    level: str = "info",
) -> None:
    logger = logging.getLogger()

    extra: dict[str, Any] = {
        "event": event,
        "path": path,
        "status": status,
        "error": error,
    }

    level = level.lower()

    if level == "debug":
        logger.debug(message, extra=extra)
    elif level == "warning":
        logger.warning(message, extra=extra)
    elif level == "error":
        logger.error(message, extra=extra)
    elif level == "critical":
        logger.critical(message, extra=extra)
    else:
        logger.info(message, extra=extra)
