from datetime import UTC, datetime

from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from src.config.settings import DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()


class FileRecord(Base):
    __tablename__ = "files"

    id = Column(Integer, primary_key=True)
    path = Column(String, nullable=False)
    status = Column(String, nullable=False)
    lines = Column(Integer)
    words = Column(Integer)
    error = Column(String, nullable=True)
    created_at = Column(String, default=lambda: datetime.now(UTC).isoformat())
    processed_at = Column(String, nullable=True)


def get_db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def insert_file_record(path: str):
    db = SessionLocal()
    record = FileRecord(path=path, status="QUEUED")
    db.add(record)
    db.commit()
    db.close()


def update_file_record(path: str, status: str, lines: int, words: int, error: str | None):
    db = SessionLocal()
    record = db.query(FileRecord).filter_by(path=path).first()
    if record:
        record.status = status
        record.lines = lines
        record.words = words
        record.error = error
        record.processed_at = datetime.now(UTC).isoformat()
        db.commit()
    db.close()
