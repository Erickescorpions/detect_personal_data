from app import create_app, initialize_model
import os
from dotenv import load_dotenv

load_dotenv()
env = os.getenv('FLASK_ENV', 'development')

config_map = {
    'development': 'config.DevelopmentConfig',
    'testing': 'config.TestingConfig',
    'production': 'config.ProductionConfig'
}

app = create_app(config_map.get(env, 'config.DevelopmentConfig'))
model = initialize_model()