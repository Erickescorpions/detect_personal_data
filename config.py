import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "clave-super-secreta")

    # Base de datos
    DB_USER = os.environ.get("DATABASE_USER")
    DB_PASSWORD = os.environ.get("DATABASE_PASSWORD")
    DB_HOST = os.environ.get("DATABASE_HOST", "localhost")
    DB_PORT = os.environ.get("DATABASE_PORT", "3306")
    DB_NAME = os.environ.get("DATABASE_NAME")
    DB_ENGINE = os.environ.get("DATABASE_ENGINE", "mysql+pymysql")

    # SQLAlchemy
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SQLALCHEMY_DATABASE_URI = (
        f"{DB_ENGINE}://{DB_USER}:{DB_PASSWORD}" f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )

    # Modo mantenimiento
    MAINTENANCE_MODE = os.getenv("MAINTENANCE_MODE", "false").lower() == "true"
    VITE_DEV = os.getenv("VITE_DEV", "false").lower() == "true"


class DevelopmentConfig(Config):
    DEBUG = True
    LOG_LEVEL = "DEBUG"


class TestingConfig(Config):
    TESTING = True
    DB_NAME = os.environ.get("TEST_DATABASE_NAME", "test_db")
    LOG_LEVEL = "WARNING"

    SQLALCHEMY_DATABASE_URI = (
        f"{Config.DB_ENGINE}://{Config.DB_USER}:{Config.DB_PASSWORD}"
        f"@{Config.DB_HOST}:{Config.DB_PORT}/{DB_NAME}"
    )


class ProductionConfig(Config):
    DEBUG = False
    LOG_LEVEL = "INFO"
