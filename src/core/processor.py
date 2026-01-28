import time
from typing import Tuple, Dict, Optional

from src.config.logger import log_event
from src.config.settings import RETRY_DELAYS


def calculate_metrics(content: str) -> Tuple[int, int]:
    lines_count = content.count("\n") + (1 if content else 0)
    words_count = len(content.split())
    return lines_count, words_count


def process_file(path: str) -> None | dict[str, str | int | None] | dict[str, str | int]:
    attempts = len(RETRY_DELAYS) + 1

    for attempt in range(1, attempts + 1):
        try:
            log_event("processing", f"Processing attempt {attempt}", path, "IN_PROGRESS")

            with open(path, "r", encoding="utf-8") as f:
                content = f.read()

            lines_count, words_count = calculate_metrics(content)

            log_event("processed", "File processed successfully", path, "OK")

            return {"status": "OK", "lines": lines_count, "words": words_count, "error": None}

        except Exception as e:
            error_msg = str(e)

            if attempt <= len(RETRY_DELAYS):
                delay = RETRY_DELAYS[attempt - 1]
                log_event("retry", f"Retry in {delay}s", path, "RETRY", error_msg)
                time.sleep(delay)
            else:
                log_event("failed", "Processing failed after retries", path, "FAILED", error_msg)
                return {"status": "FAILED", "lines": 0, "words": 0, "error": error_msg}
