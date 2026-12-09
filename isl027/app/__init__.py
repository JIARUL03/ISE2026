from flask import Blueprint, Flask, abort, request
from flask_login import LoginManager, current_user
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError
from config import Config

db = SQLAlchemy()
web = Blueprint("web", __name__)
login = LoginManager()
login.login_view = "web.signin"


def allow(*roles):
    if not current_user.is_authenticated or current_user.role not in roles:
        abort(403)


def field(name, limit):
    value = request.form.get(name, "").strip()
    if not 0 < len(value) <= limit:
        abort(400, description=f"Invalid {name}.")
    return value


def create_app():
    from . import auth, dashboard, equipment, reservations, review, circulation, maintenance, admin, seed
    app = Flask(__name__)
    app.config.from_object(Config)
    url = make_url(app.config["SQLALCHEMY_DATABASE_URI"] or "")
    if url.drivername != "mysql+pymysql" or url.database != "labreserve_academic" or not app.secret_key:
        raise ValueError("Configure DATABASE_URL for labreserve_academic and set SECRET_KEY.")
    db.init_app(app)
    login.init_app(app)
    CSRFProtect(app)
    app.register_blueprint(web)
    app.cli.add_command(seed.init_db)
    app.register_error_handler(SQLAlchemyError, dashboard.database_error)
    return app
