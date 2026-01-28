import logging

from src.config.settings import LOG_FILE


class ContextFilter(logging.Filter):
    def filter(self, record):
        record.event = getattr(record, "event", "-")
        record.path = getattr(record, "path", "-")
        record.status = getattr(record, "status", "-")
        record.error = getattr(record, "error", "-")
        return True


def setup_logging():
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(threadName)s | %(message)s | "
        "event=%(event)s path=%(path)s status=%(status)s error=%(error)s"
    )

    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    if logger.hasHandlers():
        logger.handlers.clear()

    file_handler = logging.FileHandler(LOG_FILE)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    logger.addFilter(ContextFilter())


def log_event(event, message="", path="", status="", error="", level="info"):
    logger = logging.getLogger()

    extra = {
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
