import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
DB_DIR = DATA_DIR / "db"
LOG_DIR = DATA_DIR / "logs"
WATCH_DIR = DATA_DIR / "watch_folder"

# Создаём папки при старте приложения
DB_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)
WATCH_DIR.mkdir(parents=True, exist_ok=True)

# Watcher
WATCH_PATH = os.getenv("WATCH_PATH", str(WATCH_DIR))
FILE_PATTERN = r"^test_\d+\.txt$"
STABILIZE_WAIT_SECONDS = 2

# Retry
RETRY_DELAYS = [1, 3, 5]

# Logging
LOG_FILE = str(LOG_DIR / "service.log")

# Database
DATABASE_URL = f"sqlite:///{DB_DIR / 'files.db'}"

# API
API_HOST = "0.0.0.0"
API_PORT = 8000
