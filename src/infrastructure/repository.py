from typing import TypedDict

from sqlalchemy import case, func
from sqlalchemy.orm import Session

from src.infrastructure.database import FileRecord


class StatsResult(TypedDict):
    """Структура агрегированной статистики по файлам."""

    total: int
    ok: int
    failed: int


def get_stats(db: Session) -> StatsResult:
    """
    Возвращает агрегированную статистику по обработанным файлам.

    Args:
        db: Активная сессия БД

    Returns:
        Словарь со статистикой: total, ok, failed
    """
    total, ok, failed = db.query(
        func.count(FileRecord.id),
        func.sum(case((FileRecord.status == "OK", 1), else_=0)),
        func.sum(case((FileRecord.status == "FAILED", 1), else_=0)),
    ).one()

    return {
        "total": int(total or 0),
        "ok": int(ok or 0),
        "failed": int(failed or 0),
    }


def get_last_files(db: Session, limit: int = 20) -> list[type[FileRecord]]:
    """
    Возвращает последние записи о файлах из БД.

    Args:
        db: Сессия БД
        limit: Максимальное количество записей

    Returns:
        Список ORM-объектов FileRecord
    """
    return (
        db.query(FileRecord)
        .order_by(FileRecord.id.desc())
        .limit(limit)
        .all()
    )
