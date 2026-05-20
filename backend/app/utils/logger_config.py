# logger_config.py
import logging
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent.parent
LOG_DIR = BASE_DIR / "logs"
def setup_logger(name, filename):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    os.makedirs(LOG_DIR, exist_ok=True)
    if not logger.handlers:  # Avoid duplicate handlers
        handler = logging.FileHandler(LOG_DIR / filename, mode="a")
        formatter = logging.Formatter('%(asctime)s --|-- %(name)s --|-- %(levelname)s --|--  %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger
