from flask import Blueprint

auth = Blueprint("auth", __name__, url_prefix="/auth")


@auth.route("/test")
def auth_test():
    return "Authentication is working!"


@auth.route("/login")
def login():
    return "Login page"


@auth.route("/register")
def register():
    return "Register page"