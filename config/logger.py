
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


# =====================================================
# LOG FILE CONFIGURATION
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_DIRECTORY = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIRECTORY / "nexus_ai.log"

# Automatically create logs folder
LOG_DIRECTORY.mkdir(parents=True, exist_ok=True)


# =====================================================
# LOGGER SETUP
# =====================================================

def get_logger(name="NEXUS_AI"):

    logger = logging.getLogger(name)

    logger.setLevel(logging.INFO)
    logger.propagate = False

    # Prevent duplicate handlers
    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Save logs to file with automatic rotation
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8"
    )

    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    # Display logs in terminal
    console_handler = logging.StreamHandler()

    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


# Shared application logger
logger = get_logger()
