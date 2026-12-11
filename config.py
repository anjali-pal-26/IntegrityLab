import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
BASELINE_FILE = os.path.join(DATA_DIR, "baseline.json")
DB_FILE = os.path.join(DATA_DIR, "fim.db")
DEFAULT_MONITOR_PATH = os.path.join(BASE_DIR, "test_folder")

HASH_ALGORITHM = "sha256"
CHUNK_SIZE = 65536  # read files in 64 KB pieces

# Files and folders to ignore (noisy or temporary)
EXCLUDE_EXTENSIONS = {".tmp", ".swp", ".log", ".part"}
EXCLUDE_DIRS = {"__pycache__", ".git", "venv", ".venv", "node_modules"}

# Changes to these file types are treated as High severity
CRITICAL_EXTENSIONS = {".exe", ".dll", ".sys", ".bat", ".cmd", ".ps1",
                       ".vbs", ".js", ".py", ".ini", ".conf", ".cfg", ".config"}

os.makedirs(DATA_DIR, exist_ok=True)
