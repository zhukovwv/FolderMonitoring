import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


WATCH_PATH = os.getenv("WATCH_PATH", "./watch_folder")

FILE_PATTERN = r"^test_\d+\.txt$"
STABILIZE_WAIT_SECONDS = 2

LOG_FILE = "service.log"

RETRY_DELAYS = [1, 3, 5]

# database
DATABASE_URL = "sqlite:///./files.db"
