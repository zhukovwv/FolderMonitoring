from datetime import UTC, datetime
from typing import Generator, Optional

from sqlalchemy import Integer, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session

from src.config.settings import DATABASE_URL


# ---------- Engine & Session ----------

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)


# ---------- Base Model ----------

class Base(DeclarativeBase):
    """Базовый класс для всех ORM-моделей."""


# ---------- ORM Model ----------

class FileRecord(Base):
    """
    ORM-модель записи об обработке файла.
    """

    __tablename__ = "files"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    path: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False)

    lines: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    words: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    error: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    created_at: Mapped[str] = mapped_column(
        String, default=lambda: datetime.now(UTC).isoformat()
    )
    processed_at: Mapped[Optional[str]] = mapped_column(String, nullable=True)


# ---------- Dependency ----------

def get_db_session() -> Generator[Session, None, None]:
    """
    FastAPI dependency.
    Даёт сессию БД и гарантированно закрывает её после запроса.
    """
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------- CRUD Operations ----------

def insert_file_record(path: str) -> None:
    """
    Создаёт запись о файле со статусом QUEUED.
    """
    with SessionLocal() as db:
        record = FileRecord(path=path, status="QUEUED")
        db.add(record)
        db.commit()


def update_file_record(
    path: str,
    status: str,
    lines: Optional[int],
    words: Optional[int],
    error: Optional[str],
) -> None:
    """
    Обновляет запись о файле после обработки.
    """
    with SessionLocal() as db:
        record: FileRecord | None = db.query(FileRecord).filter_by(path=path).first()

        if record is None:
            return

        record.status = status
        record.lines = lines
        record.words = words
        record.error = error
        record.processed_at = datetime.now(UTC).isoformat()

        db.commit()
