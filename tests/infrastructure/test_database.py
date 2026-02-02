from sqlalchemy import inspect

from src.infrastructure.database import engine, init_db


def test_tables_created():
    """
    Проверяем, что таблица создаётся сервисом
    """
    init_db()

    inspector = inspect(engine)
    tables = inspector.get_table_names()

    assert "files" in tables
