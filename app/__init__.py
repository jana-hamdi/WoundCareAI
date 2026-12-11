
from flask import Flask
from flask_login import LoginManager
from .config import Config
from .routes import main
from .auth import auth
from .doctor import doctor

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    app.register_blueprint(main)
    app.register_blueprint(auth)
    app.register_blueprint(doctor)

    return app
