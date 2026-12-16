
from flask import Flask
from flask_login import LoginManager

from .config import Config
from .routes import main
from .auth import auth
from .doctor import doctor
from .database import get_db, close_db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    @login_manager.user_loader
    def load_user(user_id):
        from .models import User

        try:
            role, db_id = user_id.split(":", 1)
            db_id = int(db_id)
        except (ValueError, AttributeError):
            return None

        if role == "doctor":
            row = get_db().execute(
                "SELECT doctor_id AS id, name, email FROM doctors WHERE doctor_id = ?",
                (db_id,),
            ).fetchone()

        elif role == "patient":
            row = get_db().execute(
                "SELECT patient_id AS id, name, email FROM patients WHERE patient_id = ?",
                (db_id,),
            ).fetchone()

        else:
            return None

        if row is None:
            return None

        return User(row["id"], row["name"], row["email"], role)

    app.register_blueprint(main)
    app.register_blueprint(auth)
    app.register_blueprint(doctor)

    app.teardown_appcontext(close_db)

    return app
