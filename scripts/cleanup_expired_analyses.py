import os
from dotenv import load_dotenv

load_dotenv()

from app import create_app
from app.application.use_cases.cleanup_expired_analyses import (
    cleanup_expired_analyses,
)

from config import DevelopmentConfig, TestingConfig, ProductionConfig

env = os.getenv("FLASK_ENV", "development")

config_map = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}

app = create_app(config_map.get(env, DevelopmentConfig))

with app.app_context():
    cleanup_expired_analyses()
