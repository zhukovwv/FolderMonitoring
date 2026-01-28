from src.config.logger import log_event
from src.config.settings import RETRY_DELAYS
from src.core.utils import retry


def process_file(path: str) -> dict:
    def read_file():
        with open(path, encoding="utf-8") as f:
            return f.readlines()

    try:
        lines = retry(
            read_file,
            delays=RETRY_DELAYS,
            on_retry=lambda attempt, e: log_event(
                "retry",
                f"Retry {attempt} reading file",
                path=path,
                error=str(e),
                status="RETRY",
                level="warning",
            ),
        )

        lines_count = len(lines)
        words_count = sum(len(line.split()) for line in lines)

        return {
            "status": "OK",
            "lines": lines_count,
            "words": words_count,
            "error": None,
        }

    except Exception as e:
        log_event(
            "failed", "Processing failed after retries", path=path, error=str(e), level="error"
        )

        return {
            "status": "FAILED",
            "lines": 0,
            "words": 0,
            "error": str(e),
        }
