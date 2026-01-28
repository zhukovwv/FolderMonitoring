from typing import Annotated, List

from fastapi import APIRouter, Depends
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.orm import Session

from src.api.schemas import FileOut, HealthOut, StatsOut
from src.infrastructure.database import get_db_session
from src.infrastructure.queue_manager import file_queue
from src.infrastructure.repository import get_last_files, get_stats

router = APIRouter()

DBSession = Annotated[Session, Depends(get_db_session)]

FILES_LIMIT = 20


@router.get("/health", response_model=HealthOut)
async def health() -> HealthOut:
    return HealthOut(status="ok")


@router.get("/stats", response_model=StatsOut)
async def stats(db: DBSession) -> StatsOut:
    stats_data: dict = await run_in_threadpool(get_stats, db)

    return StatsOut(
        total=stats_data["total"],
        ok=stats_data["ok"],
        failed=stats_data["failed"],
        queued=file_queue.qsize(),
    )


@router.get("/files", response_model=List[FileOut])
async def files(db: DBSession) -> List[FileOut]:
    return await run_in_threadpool(get_last_files, db, FILES_LIMIT)
