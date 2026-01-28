from typing import TypedDict, Optional


class FileProcessResult(TypedDict):
    status: str          # "OK" | "FAILED"
    lines: int
    words: int
    error: Optional[str]
