import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_FORMAT = (
    "%(asctime)s | %(levelname)-8s | " "%(name)s | %(module)s:%(lineno)d | %(message)s"
)


def setup_logger(log_dir: Path, log_level: str = "INFO"):
    log_dir.mkdir(parents=True, exist_ok=True)

    log_file = log_dir / "heria.log"

    handler = RotatingFileHandler(
        log_file,
        maxBytes=5 * 1024 * 1024,
        backupCount=8,
        encoding="utf-8",
    )

    formatter = logging.Formatter(LOG_FORMAT)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()

    level = getattr(logging, log_level.upper(), logging.INFO)
    root_logger.setLevel(level)

    root_logger.addHandler(handler)
