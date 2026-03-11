import psutil
import os

import logging
logger = logging.getLogger(__name__)

def log_mem(label=""):
    process = psutil.Process(os.getpid())
    mem = process.memory_info().rss / (1024 * 1024)
    logger.debug(f"[MEM] {label}: {mem:.2f} MB")