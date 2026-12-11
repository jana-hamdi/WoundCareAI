from flask import Blueprint

auth = Blueprint("auth", __name__, url_prefix="/auth")

@auth.route("/test")
def auth_test():
    return "Authentication is working!"