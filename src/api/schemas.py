from pydantic import BaseModel, ConfigDict
from typing import Optional


class FileOut(BaseModel):
    id: int
    path: str
    status: str
    lines: Optional[int]
    words: Optional[int]
    error: Optional[str]
    created_at: str
    processed_at: Optional[str]

    model_config = ConfigDict(from_attributes=True)


class HealthOut(BaseModel):
    status: str

class StatsOut(BaseModel):
    total: int
    ok: int
    failed: int
    queued: int
