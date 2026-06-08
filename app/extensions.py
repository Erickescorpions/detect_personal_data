from concurrent.futures import ThreadPoolExecutor
from flask_sqlalchemy import SQLAlchemy
import os

executor = ThreadPoolExecutor(max_workers=os.cpu_count() or 4)
db = SQLAlchemy()
