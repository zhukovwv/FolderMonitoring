from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import func

from database import SessionLocal, FileRecord
from queue_manager import file_queue

app = FastAPI(title="Folder Monitoring Service")


@app.get("/health")
async def health():
    return {"status": "ok"}


def get_stats_sync():
    db = SessionLocal()
    try:
        total = db.query(func.count(FileRecord.id)).scalar()
        ok = db.query(func.count(FileRecord.id)).filter(FileRecord.status == "OK").scalar()
        failed = db.query(func.count(FileRecord.id)).filter(FileRecord.status == "FAILED").scalar()
        return total, ok, failed
    finally:
        db.close()


@app.get("/stats")
async def stats():
    total, ok, failed = await run_in_threadpool(get_stats_sync)
    queued = file_queue.qsize()

    return {
        "total": total,
        "ok": ok,
        "failed": failed,
        "queued": queued,
    }


def get_last_files_sync():
    db = SessionLocal()
    try:
        records = (
            db.query(FileRecord)
            .order_by(FileRecord.id.desc())
            .limit(20)
            .all()
        )

        return [
            {
                "id": r.id,
                "path": r.path,
                "status": r.status,
                "lines": r.lines,
                "words": r.words,
                "error": r.error,
                "created_at": r.created_at,
                "processed_at": r.processed_at,
            }
            for r in records
        ]
    finally:
        db.close()


@app.get("/files")
async def files():
    return await run_in_threadpool(get_last_files_sync)
