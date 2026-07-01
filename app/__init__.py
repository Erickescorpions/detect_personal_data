from flask import Flask
from pathlib import Path
from .router import main_bp
from .infrastructure.logging.logger import setup_logger
from .extensions import db
from werkzeug.middleware.proxy_fix import ProxyFix
from flask_wtf.csrf import CSRFProtect

csrf = CSRFProtect()

def create_app(config_class="config.DevelopmentConfig"):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    upload_path = Path(app.instance_path) / "uploads"
    upload_path.mkdir(parents=True, exist_ok=True)

    temp_path = Path(app.instance_path) / "temp"
    temp_path.mkdir(parents=True, exist_ok=True)

    app.config["UPLOAD_FOLDER"] = upload_path
    app.config["TEMP_FOLDER"] = temp_path

    app.register_blueprint(main_bp)

    log_dir = Path(app.instance_path) / "logs"
    setup_logger(log_dir)

    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_pre_ping": True
    }

    app.wsgi_app = ProxyFix(
        app.wsgi_app,
        x_for=1,
        x_proto=1,
        x_host=1,
        x_prefix=1
    )

    db.init_app(app)
    csrf.init_app(app)

    return app
