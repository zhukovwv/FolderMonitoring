import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# --------------------------------------------------
# Base paths
# --------------------------------------------------
BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
DB_DIR = DATA_DIR / "db"
LOG_DIR = DATA_DIR / "logs"
WATCH_DIR = DATA_DIR / "watch_folder"

# Создаём runtime-папки автоматически
DB_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)
WATCH_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# Watcher settings
# --------------------------------------------------
WATCH_PATH = os.getenv("WATCH_PATH", str(WATCH_DIR))
FILE_PATTERN = r"^test_\d+\.txt$"
STABILIZE_WAIT_SECONDS = int(os.getenv("STABILIZE_WAIT_SECONDS", 2))

# --------------------------------------------------
# Retry settings
# --------------------------------------------------
RETRY_DELAYS = list(map(int, os.getenv("RETRY_DELAYS", "1,3,5").split(",")))

# --------------------------------------------------
# Logging
# --------------------------------------------------
LOG_FILE = os.getenv("LOG_FILE", str(LOG_DIR / "service.log"))
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# --------------------------------------------------
# Database
# --------------------------------------------------
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_DIR / 'files.db'}")

# --------------------------------------------------
# API
# --------------------------------------------------
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))
