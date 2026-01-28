import os
import tempfile

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.infrastructure import database
from src.infrastructure.database import Base, FileRecord


def setup_test_db():
    fd, path = tempfile.mkstemp()
    os.close(fd)

    engine = create_engine(f"sqlite:///{path}", connect_args={"check_same_thread": False})
    testing_session_local = sessionmaker(bind=engine)

    Base.metadata.create_all(bind=engine)

    return path, testing_session_local


def test_insert_and_update_file_record(monkeypatch):
    db_path, testing_session_local = setup_test_db()

    monkeypatch.setattr(database, "SessionLocal", testing_session_local)

    database.insert_file_record("test_path.txt")

    db = testing_session_local()
    record = db.query(FileRecord).first()

    assert record.path == "test_path.txt"
    assert record.status == "QUEUED"
    assert record.processed_at is None
    db.close()

    database.update_file_record("test_path.txt", "OK", 5, 10, None)

    db = testing_session_local()
    updated = db.query(FileRecord).first()

    assert updated.status == "OK"
    assert updated.lines == 5
    assert updated.words == 10
    assert updated.processed_at is not None

    db.close()
    os.remove(db_path)
