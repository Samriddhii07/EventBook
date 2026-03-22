from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_mail import Mail
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
mail = Mail()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to continue.'

    from app.routes.auth import auth
    from app.routes.events import events
    from app.routes.bookings import bookings
    from app.routes.dashboard import dashboard

    app.register_blueprint(auth)
    app.register_blueprint(events)
    app.register_blueprint(bookings)
    app.register_blueprint(dashboard)

    return app

