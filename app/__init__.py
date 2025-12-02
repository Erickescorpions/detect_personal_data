from flask import Flask
from .router import main_bp

def create_app(config_class="config.DevelopmentConfig"):
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.register_blueprint(main_bp, url_prefix='/')
    return app
