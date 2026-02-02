from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from src.api.routes import router
from src.config.logger import log_event, setup_logging
from src.config.settings import API_HOST, API_PORT, WATCH_PATH
from src.core.watcher import FileEventHandler, FolderWatcher
from src.infrastructure.database import init_db
from src.infrastructure.queue_manager import file_queue
from src.infrastructure.worker import FileWorker


def create_app() -> FastAPI:
    """
    Фабрика FastAPI-приложения.
    Создаёт и настраивает все зависимости сервиса.
    """

    event_handler = FileEventHandler(file_queue)
    worker = FileWorker(file_queue, event_handler)
    watcher = FolderWatcher(WATCH_PATH, event_handler)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        """Управляет жизненным циклом фоновых сервисов."""
        setup_logging()
        log_event("startup", "Service starting", level="info")

        init_db()
        worker.start()
        watcher.start()

        log_event("startup", "Watcher and worker started", level="info")

        yield

        log_event("shutdown", "Service shutting down", level="info")

        watcher.stop()
        worker.stop()

        log_event("shutdown", "Service stopped", level="info")

    app = FastAPI(lifespan=lifespan)
    app.include_router(router)

    return app


app: FastAPI = create_app()


if __name__ == "__main__":
    uvicorn.run("src.main:app", host=API_HOST, port=API_PORT, reload=False)
