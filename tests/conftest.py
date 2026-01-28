import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.api.routes import router
from src.infrastructure.database import Base

TEST_DB_URL = "sqlite:///./test_files.db"

engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(bind=engine)


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(autouse=True)
def clean_tables():
    """Очищаем таблицы перед КАЖДЫМ тестом"""
    with engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(table.delete())


@pytest.fixture
def db_session(monkeypatch):
    monkeypatch.setattr("src.infrastructure.database.SessionLocal", TestingSessionLocal)
    monkeypatch.setattr("src.api.routes.SessionLocal", TestingSessionLocal)

    db = TestingSessionLocal()
    yield db
    db.close()


@pytest.fixture
def client():
    app = FastAPI()
    app.include_router(router)
    return TestClient(app)
