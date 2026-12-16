
from flask_login import UserMixin


class User(UserMixin):
    def __init__(self, user_id, name, email, role):
        self.id = f"{role}:{user_id}"
        self.name = name
        self.email = email
        self.role = role
