from flask import Blueprint, request, jsonify
from flask_login import login_user, logout_user, current_user
from .database import get_db
from .models import User
from .security import verify_password

auth = Blueprint("auth", __name__, url_prefix="/auth")

@auth.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required"}), 400

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    db = get_db()

    doctor = db.execute(
        "SELECT doctor_id, name, email, password_hash FROM doctors WHERE email = ?",
        (email,),
    ).fetchone()

    if doctor is None or not verify_password(password, doctor["password_hash"]):
        return jsonify({"error": "Invalid email or password"}), 401

    user = User(
        doctor["doctor_id"],
        doctor["name"],
        doctor["email"],
        "doctor",
    )

    login_user(user)

    return jsonify({
        "message": "Login successful",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
        },
    }), 200

@auth.route("/logout", methods=["POST"])
def logout():
    if not current_user.is_authenticated:
        return jsonify({"error": "You are not logged in"}), 401

    logout_user()

    return jsonify({
        "message": "Logout successful"
    }), 200
