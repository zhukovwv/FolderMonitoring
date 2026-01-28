import time
import threading
import uvicorn
from fastapi import FastAPI

from api.routes import router
from config.logger import setup_logging
from config.settings import API_HOST, API_PORT
from core.watcher import start_watcher
from infrastructure.database import init_db
from infrastructure.queue_manager import file_queue
from infrastructure.worker import FileWorker


def start_api():
    app = FastAPI()
    app.include_router(router)
    uvicorn.run(app, host=API_HOST, port=API_PORT)


def main():
    setup_logging()
    init_db()

    FileWorker(file_queue).start()
    observer = start_watcher()

    api_thread = threading.Thread(target=start_api, daemon=True)
    api_thread.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()


if __name__ == "__main__":
    main()
