from flask import Flask
from pathlib import Path
from .router import main_bp
from .infrastructure.logging.logger import setup_logger
from .extensions import db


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

    # Configuración del logger
    log_dir = Path(app.instance_path) / "logs"
    setup_logger(log_dir)

    # Configuracion de la bd
    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f"{app.config['DB_ENGINE']}://{app.config['DB_USER']}:{app.config['DB_PASSWORD']}@"
        f"{app.config['DB_HOST']}:{app.config['DB_PORT']}/{app.config['DB_NAME']}"
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        "pool_pre_ping": True
    }

    db.init_app(app)

    return app
