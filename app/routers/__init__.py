from flask import Blueprint

# Create blueprints
auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")
quiz_bp = Blueprint("quiz", __name__, url_prefix="/api/quizzes")
response_bp = Blueprint("response", __name__, url_prefix="/api/responses")

# Import routes to register them on the blueprints
from app.routers import auth, quiz, response  # noqa: F401
