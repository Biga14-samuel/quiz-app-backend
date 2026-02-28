from flask import request
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    get_jwt_identity,
    jwt_required,
)

from app import db
from app.models import User
from app.routers import auth_bp
from app.utils import (
    error_response,
    get_current_user,
    success_response,
    validate_email,
    validate_password,
)


@auth_bp.route("/register", methods=["POST"])
def register():
    """
    Register a new user.

    Body JSON:
    {
        "username": "john_doe",
        "email": "john@example.com",
        "password": "password123"
    }
    """
    try:
        data = request.get_json(silent=True) or {}
        if not data:
            return error_response("Aucune donnee fournie", 400)

        username = (data.get("username") or "").strip()
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""

        errors = {}

        if not username or len(username) < 3:
            errors["username"] = (
                "Le nom d'utilisateur doit contenir au moins 3 caracteres"
            )

        if not email or not validate_email(email):
            errors["email"] = "Email invalide"

        is_valid, msg = validate_password(password)
        if not is_valid:
            errors["password"] = msg

        if errors:
            return error_response("Erreurs de validation", 400, errors)

        if User.query.filter_by(email=email).first():
            return error_response("Cet email est deja utilise", 400)

        if User.query.filter_by(username=username).first():
            return error_response("Ce nom d'utilisateur est deja pris", 400)

        user = User(username=username, email=email)
        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        identity = str(user.id)
        access_token = create_access_token(identity=identity)
        refresh_token = create_refresh_token(identity=identity)

        return success_response(
            data={
                "user": user.to_dict(),
                "access_token": access_token,
                "refresh_token": refresh_token,
            },
            message="Inscription reussie",
            status=201,
        )

    except Exception as exc:
        db.session.rollback()
        return error_response(f"Erreur serveur: {str(exc)}", 500)


@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Log in an existing user.

    Body JSON:
    {
        "email": "john@example.com",
        "password": "password123"
    }
    """
    try:
        data = request.get_json(silent=True) or {}

        if not data:
            return error_response("Aucune donnee fournie", 400)

        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""

        if not email or not password:
            return error_response("Email et mot de passe requis", 400)

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            return error_response("Email ou mot de passe incorrect", 401)

        identity = str(user.id)
        access_token = create_access_token(identity=identity)
        refresh_token = create_refresh_token(identity=identity)

        return success_response(
            data={
                "user": user.to_dict(),
                "access_token": access_token,
                "refresh_token": refresh_token,
            },
            message="Connexion reussie",
        )

    except Exception as exc:
        return error_response(f"Erreur serveur: {str(exc)}", 500)


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    """
    Refresh the access token using a refresh token.

    Headers:
        Authorization: Bearer <refresh_token>
    """
    try:
        current_user_id = get_jwt_identity()
        new_access_token = create_access_token(identity=str(current_user_id))

        return success_response(
            data={"access_token": new_access_token},
            message="Token rafraichi",
        )

    except Exception as exc:
        return error_response(f"Erreur serveur: {str(exc)}", 500)


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_me():
    """
    Fetch the current authenticated user.

    Headers:
        Authorization: Bearer <access_token>
    """
    try:
        current_user = get_current_user()

        if not current_user:
            return error_response("Utilisateur non trouve", 404)

        return success_response(
            data={"user": current_user.to_dict()},
            message="Utilisateur recupere",
        )

    except Exception as exc:
        return error_response(f"Erreur serveur: {str(exc)}", 500)


@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    """
    Log out the current user (client-side token removal).
    """
    return success_response(message="Deconnexion reussie")


@auth_bp.route("/profile", methods=["PUT"])
@jwt_required()
def update_profile():
    """
    Update the profile of the current user.

    Body JSON:
    {
        "username": "new_username",
        "email": "new@example.com"
    }
    """
    try:
        current_user = get_current_user()

        if not current_user:
            return error_response("Utilisateur non trouve", 404)

        data = request.get_json(silent=True) or {}

        if not data:
            return error_response("Aucune donnee fournie", 400)

        if "username" in data:
            username = (data.get("username") or "").strip()
            if len(username) < 3:
                return error_response(
                    "Le nom d'utilisateur doit contenir au moins 3 caracteres",
                    400,
                )

            existing = User.query.filter_by(username=username).first()
            if existing and existing.id != current_user.id:
                return error_response("Ce nom d'utilisateur est deja pris", 400)

            current_user.username = username

        if "email" in data:
            email = (data.get("email") or "").strip().lower()
            if not validate_email(email):
                return error_response("Email invalide", 400)

            existing = User.query.filter_by(email=email).first()
            if existing and existing.id != current_user.id:
                return error_response("Cet email est deja utilise", 400)

            current_user.email = email

        db.session.commit()

        return success_response(
            data={"user": current_user.to_dict()},
            message="Profil mis a jour",
        )

    except Exception as exc:
        db.session.rollback()
        return error_response(f"Erreur serveur: {str(exc)}", 500)


@auth_bp.route("/change-password", methods=["POST"])
@jwt_required()
def change_password():
    """
    Change the password of the current user.

    Body JSON:
    {
        "old_password": "oldpass123",
        "new_password": "newpass456"
    }
    """
    try:
        current_user = get_current_user()

        if not current_user:
            return error_response("Utilisateur non trouve", 404)

        data = request.get_json(silent=True) or {}

        if not data:
            return error_response("Aucune donnee fournie", 400)

        old_password = data.get("old_password") or ""
        new_password = data.get("new_password") or ""

        if not old_password or not new_password:
            return error_response("Ancien et nouveau mot de passe requis", 400)

        if not current_user.check_password(old_password):
            return error_response("Ancien mot de passe incorrect", 401)

        is_valid, msg = validate_password(new_password)
        if not is_valid:
            return error_response(msg, 400)

        current_user.set_password(new_password)
        db.session.commit()

        return success_response(message="Mot de passe change avec succes")

    except Exception as exc:
        db.session.rollback()
        return error_response(f"Erreur serveur: {str(exc)}", 500)
