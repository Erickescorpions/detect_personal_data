from concurrent.futures import ThreadPoolExecutor
from flask_sqlalchemy import SQLAlchemy

executor = ThreadPoolExecutor(max_workers=1)
db = SQLAlchemy()
