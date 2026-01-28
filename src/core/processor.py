from typing import Callable, List

from src.config.logger import log_event
from src.config.settings import RETRY_DELAYS
from src.core.types import FileProcessResult
from src.core.utils import retry


def _read_file(path: str) -> List[str]:
    with open(path, encoding="utf-8") as f:
        return f.readlines()


def process_file(path: str) -> FileProcessResult:
    """
    Читает файл с ретраями и считает метрики.
    Возвращает строго типизированный результат.
    """

    try:
        lines = retry(
            lambda: _read_file(path),
            delays=RETRY_DELAYS,
            on_retry=lambda attempt, e: log_event(
                event="retry",
                message=f"Retry {attempt} reading file",
                path=path,
                error=str(e),
                status="RETRY",
                level="warning",
            ),
        )

        lines_count: int = len(lines)
        words_count: int = sum(len(line.split()) for line in lines)

        return {
            "status": "OK",
            "lines": lines_count,
            "words": words_count,
            "error": None,
        }

    except Exception as e:
        log_event(
            event="failed",
            message="Processing failed after retries",
            path=path,
            error=str(e),
            level="error",
        )

        return {
            "status": "FAILED",
            "lines": 0,
            "words": 0,
            "error": str(e),
        }
