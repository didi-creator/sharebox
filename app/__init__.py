from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///sharebox.db"
    app.config["JWT_SECRET_KEY"] = "supersecretkey123"

    db.init_app(app)
    JWTManager(app)
    CORS(app)

    from app.routes.auth import auth_bp
    from app.routes.requests import requests_bp
    from app.routes.offers import offers_bp
    from app.routes.messages import messages_bp
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(requests_bp, url_prefix="/api/requests")
    app.register_blueprint(offers_bp, url_prefix="/api/requests")
    app.register_blueprint(messages_bp, url_prefix="/api/requests")

    from app.models.user import User
    from app.models.request import Request
    from app.models.offer import Offer
    from app.models.message import Message

    with app.app_context():
        db.create_all()
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///sharebox.db"
    app.config["JWT_SECRET_KEY"] = "supersecretkey123"

    db.init_app(app)
    JWTManager(app)
    CORS(app)

    from app.routes.auth import auth_bp
    from app.routes.requests import requests_bp
    from app.routes.offers import offers_bp
    from app.routes.messages import messages_bp
    from app.routes.boxes import boxes_bp
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(requests_bp, url_prefix="/api/requests")
    app.register_blueprint(offers_bp, url_prefix="/api/requests")
    app.register_blueprint(messages_bp, url_prefix="/api/requests")
    app.register_blueprint(boxes_bp, url_prefix="/api/requests")

    from app.models.user import User
    from app.models.request import Request
    from app.models.offer import Offer
    from app.models.message import Message
    from app.models.box import BoxDrop

    with app.app_context():
        db.create_all()

    return app
    return app