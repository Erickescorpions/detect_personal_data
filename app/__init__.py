from app.database.extensions import db
from .infrastructure.logging.logger import setup_logger
from .router import main_bp
from .shared.vite_utils import vite_dev
from flask import Flask
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect
from pathlib import Path
from werkzeug.middleware.proxy_fix import ProxyFix

csrf = CSRFProtect()
migrate = Migrate()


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

    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}

    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    app.jinja_env.globals["vite_dev"] = vite_dev

    return app
