from flask import jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app.extensions import db
from app.models.user import User, UserRole


class AuthController:

    def register(self, data: dict):
        name = data.get("name", "").strip()
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")
        role = data.get("role", UserRole.RESEARCHER)

        if not name or not email or not password:
            return jsonify({"error": "name, email, and password are required"}), 400

        if role not in (UserRole.ADMIN, UserRole.RESEARCHER, UserRole.REVIEWER):
            return jsonify({"error": f"Invalid role: {role}"}), 400

        if User.query.filter_by(email=email).first():
            return jsonify({"error": "Email already registered"}), 409

        user = User(name=name, email=email, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        token = create_access_token(identity=str(user.id))
        return jsonify({"user": user.to_dict(), "access_token": token}), 201

    def login(self, data: dict):
        identifier = data.get("email", "").strip() # frontend might still send 'email'
        if not identifier:
            identifier = data.get("username", "").strip()

        password = data.get("password", "")

        if not identifier or not password:
            return jsonify({"error": "username/email and password are required"}), 400

        user = User.query.filter(
            (User.email == identifier.lower()) | (User.name == identifier)
        ).first()
        
        if not user or not user.check_password(password):
            return jsonify({"error": "Invalid credentials"}), 401

        if not user.is_active:
            return jsonify({"error": "Account is deactivated"}), 403

        token = create_access_token(identity=str(user.id))
        return jsonify({"user": user.to_dict(), "access_token": token}), 200

    @jwt_required()
    def me(self):
        user_id = int(get_jwt_identity())
        user = User.query.get_or_404(user_id)
        return jsonify({"user": user.to_dict()}), 200
