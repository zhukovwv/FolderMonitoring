from sqlalchemy import case, func
from sqlalchemy.orm import Session

from src.infrastructure.database import FileRecord


def get_stats(db: Session) -> dict:
    total, ok, failed = db.query(
        func.count(FileRecord.id),
        func.sum(case((FileRecord.status == "OK", 1), else_=0)),
        func.sum(case((FileRecord.status == "FAILED", 1), else_=0)),
    ).one()

    return {
        "total": total or 0,
        "ok": ok or 0,
        "failed": failed or 0,
    }


def get_last_files(db: Session, limit: int = 20):
    return (
        db.query(FileRecord)
        .order_by(FileRecord.id.desc())  # ← Надёжно
        .limit(limit)
        .all()
    )
