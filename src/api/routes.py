from fastapi import APIRouter
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import func

from src.infrastructure.database import SessionLocal, FileRecord
from src.infrastructure.queue_manager import file_queue


router = APIRouter()


@router.get("/health")
async def health():
    return {"status": "ok"}


def get_stats_sync():
    db = SessionLocal()
    total = db.query(func.count(FileRecord.id)).scalar()
    ok = db.query(func.count(FileRecord.id)).filter(FileRecord.status == "OK").scalar()
    failed = db.query(func.count(FileRecord.id)).filter(FileRecord.status == "FAILED").scalar()
    db.close()
    return total, ok, failed


@router.get("/stats")
async def stats():
    total, ok, failed = await run_in_threadpool(get_stats_sync)
    return {"total": total, "ok": ok, "failed": failed, "queued": file_queue.qsize()}


def get_files_sync():
    db = SessionLocal()
    records = db.query(FileRecord).order_by(FileRecord.id.desc()).limit(20).all()
    db.close()
    return [r.__dict__ for r in records]


@router.get("/files")
async def files():
    return await run_in_threadpool(get_files_sync)
