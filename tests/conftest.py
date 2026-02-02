import pytest
from sqlalchemy import text
from starlette.testclient import TestClient

from src.infrastructure.database import SessionLocal, engine, init_db
from src.main import create_app


@pytest.fixture
def client():
    """
    Тестовый HTTP-клиент FastAPI,
    использует реальное приложение и lifespan
    """
    app = create_app()
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="session", autouse=True)
def initialize_database():
    """
    Инициализация основной БД перед тестами
    """
    init_db()
    yield


@pytest.fixture(autouse=True)
def clean_tables():
    """
    Очищаем таблицы перед каждым тестом,
    чтобы тесты не влияли друг на друга
    """
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM files"))


@pytest.fixture
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
