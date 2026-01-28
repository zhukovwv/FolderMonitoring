import os

from dotenv import load_dotenv

# .env
load_dotenv()

# watcher
WATCH_PATH = os.getenv("WATCH_PATH", "./watch_folder")
FILE_PATTERN = r"^test_\d+\.txt$"
STABILIZE_WAIT_SECONDS = 2

RETRY_DELAYS = [1, 3, 5]

# loger
LOG_FILE = "service.log"

# database
DATABASE_URL = "sqlite:///./files.db"

# API
API_HOST = "0.0.0.0"
API_PORT = 8000
