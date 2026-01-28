from pydantic import BaseModel, ConfigDict


class FileOut(BaseModel):
    id: int
    path: str
    status: str
    lines: int | None
    words: int | None
    error: str | None
    created_at: str
    processed_at: str | None

    model_config = ConfigDict(from_attributes=True)


class HealthOut(BaseModel):
    status: str


class StatsOut(BaseModel):
    total: int
    ok: int
    failed: int
    queued: int
