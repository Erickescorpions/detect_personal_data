from flask import Flask
from pathlib import Path
from .router import main_bp

def create_app(config_class="config.DevelopmentConfig"):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    upload_path = Path(app.instance_path) / "uploads"
    upload_path.mkdir(parents=True, exist_ok=True)

    temp_path = Path(app.instance_path) / "temp"
    temp_path.mkdir(parents=True, exist_ok=True)

    app.config["UPLOAD_FOLDER"] = upload_path
    app.config["TEMP_FOLDER"] = temp_path

    app.register_blueprint(main_bp, url_prefix="/")
    return app
