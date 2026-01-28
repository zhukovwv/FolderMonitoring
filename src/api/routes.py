from fastapi import APIRouter, Depends
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.orm import Session

from src.api.schemas import FileOut, HealthOut, StatsOut
from src.infrastructure.database import get_db_session
from src.infrastructure.queue_manager import file_queue
from src.infrastructure.repository import get_last_files, get_stats

router = APIRouter()


@router.get("/health", response_model=HealthOut)
async def health():
    return {"status": "ok"}


@router.get("/stats", response_model=StatsOut)
async def stats(db: Session = Depends(get_db_session)):
    stats_data = await run_in_threadpool(get_stats, db)

    return {
        **stats_data,
        "queued": file_queue.qsize(),
    }


@router.get("/files", response_model=list[FileOut])
async def files(db: Session = Depends(get_db_session)):
    return await run_in_threadpool(get_last_files, db, 20)
