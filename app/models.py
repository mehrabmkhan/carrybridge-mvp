from flask_login import UserMixin
from app import get_db, login_manager


class User(UserMixin):
    """Thin wrapper around a sqlite3.Row for Flask-Login compatibility."""

    def __init__(self, row):
        self.id = row["id"]
        self.name = row["name"]
        self.email = row["email"]
        self.password = row["password"]
        self.created_at = row["created_at"]

    @staticmethod
    def get_by_id(user_id):
        db = get_db()
        row = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return User(row) if row else None

    @staticmethod
    def get_by_email(email):
        db = get_db()
        row = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        return User(row) if row else None


@login_manager.user_loader
def load_user(user_id):
    return User.get_by_id(int(user_id))
