from contextlib import asynccontextmanager
from fastapi import FastAPI
import uvicorn

from src.api.routes import router
from src.config.logger import setup_logging, log_event
from src.config.settings import WATCH_PATH
from src.infrastructure.queue_manager import file_queue
from src.infrastructure.worker import FileWorker
from src.core.watcher import FolderWatcher, FileEventHandler


event_handler = FileEventHandler(file_queue)
worker = FileWorker(file_queue, event_handler)
watcher = FolderWatcher(WATCH_PATH, event_handler)


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    log_event("startup", "Service starting")

    worker.start()
    watcher.start()

    log_event("startup", "Watcher and worker started")

    yield

    log_event("shutdown", "Service shutting down")

    watcher.stop()
    worker.stop()

    log_event("shutdown", "Service stopped")


app = FastAPI(lifespan=lifespan)
app.include_router(router)


if __name__ == "__main__":
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000)
