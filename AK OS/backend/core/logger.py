
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

# Base directory (two levels up from this file)
BASE_DIR = Path(__file__).resolve().parent.parent

# Logs directory
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Log file path
LOG_FILE = LOG_DIR / "akos.log"

# Logger instance
logger = logging.getLogger("AKOS")

if not logger.handlers:
    logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    # Rotating file handler (5 MB per file, keep 5 backups)
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )
    file_handler.setFormatter(formatter)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # Attach handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)


# === Helper Logging Functions ===

def log_info(message: str):
    logger.info(message)

def log_warning(message: str):
    logger.warning(message)

def log_error(message: str):
    logger.error(message)

def log_critical(message: str):
    logger.critical(message)

def log_agent(agent_name: str, message: str):
    logger.info(f"[AGENT:{agent_name}] {message}")

def log_security(message: str):
    logger.warning(f"[SECURITY] {message}")

def log_voice(message: str):
    logger.info(f"[VOICE] {message}")

def log_project(message: str):
    logger.info(f"[PROJECT] {message}")

def log_repair(message: str):
    logger.info(f"[REPAIR] {message}")
