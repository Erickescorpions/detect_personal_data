import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_FORMAT = (
    "%(asctime)s | %(levelname)-8s | " "%(name)s | %(module)s:%(lineno)d | %(message)s"
)


def setup_logger(log_dir: Path):
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "heria.log"

    # Crea un manejador de archivo rotativo
    # 5 MB por archivo, hasta 8 archivos de respaldo
    handler = RotatingFileHandler(
        log_file, maxBytes=5 * 1024 * 1024, backupCount=8, encoding="utf-8"
    )

    formatter = logging.Formatter(LOG_FORMAT)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(handler)
