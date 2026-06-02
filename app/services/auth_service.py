from datetime import datetime, timezone, timedelta
import secrets
from flask import current_app
from flask_login import login_user, logout_user
from ..extensions import bcrypt, db
from ..models.user import User, UserRole
from ..repositories.user_repository import UserRepository


class AuthService:
    def __init__(self):
        self.user_repo = UserRepository()

    def authenticate(self, email: str, password: str, remember: bool = False):
        user = self.user_repo.get_by_email(email)
        if not user or not user.is_active:
            return None, "Invalid email or password."
        if not bcrypt.check_password_hash(user.password_hash, password):
            return None, "Invalid email or password."
        user.last_login = datetime.now(timezone.utc)
        db.session.commit()
        login_user(user, remember=remember)
        return user, None

    def logout(self):
        logout_user()

    def register_super_admin(self, first_name: str, last_name: str, email: str, password: str) -> User:
        existing = self.user_repo.get_by_email(email)
        if existing:
            raise ValueError("Email already registered.")
        user = User(
            first_name=first_name,
            last_name=last_name,
            email=email.lower().strip(),
            password_hash=bcrypt.generate_password_hash(password).decode("utf-8"),
            role=UserRole.SUPER_ADMIN,
            is_active=True,
        )
        return self.user_repo.save(user)

    def generate_password_reset_token(self, email: str):
        user = self.user_repo.get_by_email(email)
        if not user:
            return None
        token = secrets.token_urlsafe(32)
        user.password_reset_token = token
        user.password_reset_expires = datetime.now(timezone.utc) + timedelta(hours=2)
        db.session.commit()
        return token

    def reset_password(self, token: str, new_password: str) -> bool:
        user = self.user_repo.get_by_reset_token(token)
        if not user:
            return False
        if not user.password_reset_expires or datetime.now(timezone.utc) > user.password_reset_expires:
            return False
        user.password_hash = bcrypt.generate_password_hash(new_password).decode("utf-8")
        user.password_reset_token = None
        user.password_reset_expires = None
        db.session.commit()
        return True

    def change_password(self, user: User, old_password: str, new_password: str) -> bool:
        if not bcrypt.check_password_hash(user.password_hash, old_password):
            return False
        user.password_hash = bcrypt.generate_password_hash(new_password).decode("utf-8")
        db.session.commit()
        return True
