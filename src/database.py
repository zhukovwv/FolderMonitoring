from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime, UTC

from settings import DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()


class FileRecord(Base):
    __tablename__ = "files"

    id = Column(Integer, primary_key=True, index=True)
    path = Column(String, index=True)
    status = Column(String, index=True)
    lines = Column(Integer, nullable=True)
    words = Column(Integer, nullable=True)
    error = Column(Text, nullable=True)
    created_at = Column(String, default=lambda: datetime.now(UTC).isoformat())
    processed_at = Column(String, nullable=True)


def init_db():
    Base.metadata.create_all(bind=engine)


def insert_file_record(path: str):
    db = SessionLocal()
    try:
        record = FileRecord(path=path, status="QUEUED")
        db.add(record)
        db.commit()
    finally:
        db.close()


def update_file_record(path: str, status: str, lines: int, words: int, error: str | None):
    db = SessionLocal()
    try:
        record = (
            db.query(FileRecord)
            .filter(FileRecord.path == path, FileRecord.processed_at.is_(None))
            .order_by(FileRecord.id.desc())
            .first()
        )

        if record:
            record.status = status
            record.lines = lines
            record.words = words
            record.error = error
            record.processed_at = datetime.now(UTC).isoformat()
            db.commit()
    finally:
        db.close()
