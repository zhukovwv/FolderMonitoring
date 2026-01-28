from datetime import UTC, datetime

from sqlalchemy import Column, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from src.config.settings import DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class FileRecord(Base):
    __tablename__ = "files"

    id = Column(Integer, primary_key=True)
    path = Column(String, index=True)
    status = Column(String, index=True)
    lines = Column(Integer)
    words = Column(Integer)
    error = Column(Text)
    created_at = Column(String, default=lambda: datetime.now(UTC).isoformat())
    processed_at = Column(String)


def init_db():
    Base.metadata.create_all(bind=engine)


def insert_file_record(path):
    db = SessionLocal()
    db.add(FileRecord(path=path, status="QUEUED"))
    db.commit()
    db.close()


def update_file_record(path, status, lines, words, error):
    db = SessionLocal()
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
    db.close()


def get_db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
