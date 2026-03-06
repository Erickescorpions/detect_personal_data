import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'clave-super-secreta'

class DevelopmentConfig(Config):
    DEBUG = True
    DB_USER = os.environ.get('DATABASE_USER')
    DB_NAME = os.environ.get('DATABASE_NAME')
    DB_PORT = os.environ.get('DATABASE_PORT')
    DB_HOST = os.environ.get('DATABASE_HOST')
    DB_ENGINE = os.environ.get('DATABASE_ENGINE')
    DB_PASSWORD = os.environ.get('DATABASE_PASSWORD')

class TestingConfig(Config):
    TESTING = True

class ProductionConfig(Config):
    DEBUG = False