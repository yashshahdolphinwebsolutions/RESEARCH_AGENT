from flask import Blueprint, request, jsonify
from app.api.controllers.auth_controller import AuthController

auth_bp = Blueprint("auth", __name__)
controller = AuthController()


@auth_bp.post("/register")
def register():
    """POST /api/auth/register — Create a new user account."""
    data = request.get_json(force=True)
    return controller.register(data)


@auth_bp.post("/login")
def login():
    """POST /api/auth/login — Authenticate and return JWT."""
    data = request.get_json(force=True)
    return controller.login(data)


@auth_bp.get("/me")
def me():
    """GET /api/auth/me — Return current authenticated user info."""
    return controller.me()


@auth_bp.post("/logout")
def logout():
    """POST /api/auth/logout — Revoke token (client-side)."""
    return jsonify({"message": "Logged out successfully"}), 200
