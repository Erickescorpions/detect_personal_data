from app import create_app
import os
from dotenv import load_dotenv

load_dotenv()
from config import DevelopmentConfig, TestingConfig, ProductionConfig
env = os.getenv("FLASK_ENV", "development")

config_map = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig
}

app = create_app(config_map.get(env, DevelopmentConfig))
