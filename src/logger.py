import logging
from settings import LOG_FILE


class ContextFilter(logging.Filter):
    def filter(self, record):
        record.event = getattr(record, "event", "None")
        record.path = getattr(record, "path", "None")
        record.status = getattr(record, "status", "None")
        record.error = getattr(record, "error", "None")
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


def log_event(event, message="", path="", status="", error=""):
    logging.info(
        message,
        extra={
            "event": event,
            "path": path,
            "status": status,
            "error": error,
        },
    )
