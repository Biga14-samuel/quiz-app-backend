from functools import wraps
import re

from flask import jsonify
from flask_jwt_extended import get_jwt_identity

from app.models import User


def validate_email(email):
    """Validate the format of an email address."""
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return re.match(pattern, email) is not None


def validate_password(password):
    """Validate that a password is strong enough."""
    if len(password) < 6:
        return False, "Le mot de passe doit contenir au moins 6 caracteres"
    return True, "OK"


def success_response(data=None, message="Success", status=200):
    """Standardized success response payload."""
    response = {
        "status": "success",
        "message": message,
    }
    if data is not None:
        response["data"] = data
    return jsonify(response), status


def error_response(message="An error occurred", status=400, errors=None):
    """Standardized error response payload."""
    response = {
        "status": "error",
        "message": message,
    }
    if errors:
        response["errors"] = errors
    return jsonify(response), status


def get_current_user():
    """Return the currently authenticated user or None."""
    user_id = get_jwt_identity()
    if not user_id:
        return None
    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        return None
    return User.query.get(user_id)


def admin_required(fn):
    """Decorator restricting access to admin users (example)."""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        current_user = get_current_user()
        if not current_user or not getattr(current_user, "is_admin", False):
            return error_response("Admin access required", 403)
        return fn(*args, **kwargs)

    return wrapper
