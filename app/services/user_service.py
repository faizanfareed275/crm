from ..extensions import bcrypt
from ..models.user import User, UserRole
from ..repositories.user_repository import UserRepository


class UserService:
    def __init__(self):
        self.user_repo = UserRepository()

    def create_user(self, org_id: int, first_name: str, last_name: str,
                    email: str, password: str, role: UserRole = UserRole.SALES_AGENT, **kwargs) -> User:
        existing = self.user_repo.get_by_email(email)
        if existing:
            raise ValueError("Email already in use.")
        user = User(
            organization_id=org_id,
            first_name=first_name,
            last_name=last_name,
            email=email.lower().strip(),
            password_hash=bcrypt.generate_password_hash(password).decode("utf-8"),
            role=role,
            **kwargs,
        )
        return self.user_repo.save(user)

    def update_user(self, user: User, **kwargs) -> User:
        for key, value in kwargs.items():
            if hasattr(user, key) and value is not None:
                setattr(user, key, value)
        return self.user_repo.save(user)

    def deactivate(self, user: User) -> User:
        user.is_active = False
        return self.user_repo.save(user)

    def activate(self, user: User) -> User:
        user.is_active = True
        return self.user_repo.save(user)

    def get_by_org(self, org_id: int):
        return self.user_repo.get_by_org(org_id)

    def get_paginated(self, org_id: int, page: int, per_page: int, search: str = None, role: str = None):
        return self.user_repo.get_paginated_by_org(org_id, page, per_page, search, role)

    def get_agents(self, org_id: int):
        return self.user_repo.get_agents_and_managers(org_id)
