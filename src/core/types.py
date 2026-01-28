from typing import TypedDict


class FileProcessResult(TypedDict):
    status: str  # "OK" | "FAILED"
    lines: int
    words: int
    error: str | None
