from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

from app.config import config

# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()


def create_app(config_name="development"):
    """Factory pattern for creating the Flask app."""

    app = Flask(__name__)

    # Load configuration
    app.config.from_object(config[config_name])

    # Initialize extensions with the app
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    CORS(app)

    # Register blueprints (routes)
    from app.routers import auth_bp, quiz_bp, response_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(quiz_bp)
    app.register_blueprint(response_bp)

    # JWT error handlers
    @jwt.unauthorized_loader
    def unauthorized_callback(_error):
        return {"status": "error", "message": "Token manquant ou invalide"}, 401

    @jwt.invalid_token_loader
    def invalid_token_callback(_error):
        return {"status": "error", "message": "Token invalide"}, 401

    @jwt.expired_token_loader
    def expired_token_callback(_jwt_header, _jwt_payload):
        return {"status": "error", "message": "Token expire"}, 401

    # Health check route
    @app.route("/")
    def index():
        return {
            "status": "success",
            "message": "Quiz API is running",
            "version": "1.0.0",
        }

    return app