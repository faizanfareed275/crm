from typing import Optional, List
from ..extensions import db
from ..models.user import User, UserRole
from .base import BaseRepository


class UserRepository(BaseRepository[User]):
    def __init__(self):
        super().__init__(User)

    def get_by_email(self, email: str) -> Optional[User]:
        return db.session.execute(
            db.select(User).where(User.email == email.lower().strip())
        ).scalar_one_or_none()

    def get_by_org(self, org_id: int) -> List[User]:
        return db.session.execute(
            db.select(User).where(User.organization_id == org_id).order_by(User.first_name)
        ).scalars().all()

    def get_paginated_by_org(self, org_id: int, page: int, per_page: int, search: str = None, role: str = None):
        q = db.select(User).where(User.organization_id == org_id).order_by(User.first_name)
        if search:
            q = q.where(
                db.or_(
                    User.first_name.ilike(f"%{search}%"),
                    User.last_name.ilike(f"%{search}%"),
                    User.email.ilike(f"%{search}%"),
                )
            )
        if role:
            try:
                q = q.where(User.role == UserRole(role))
            except ValueError:
                pass
        return db.paginate(q, page=page, per_page=per_page, error_out=False)

    def get_by_reset_token(self, token: str) -> Optional[User]:
        return db.session.execute(
            db.select(User).where(User.password_reset_token == token)
        ).scalar_one_or_none()

    def get_agents_and_managers(self, org_id: int) -> List[User]:
        return db.session.execute(
            db.select(User).where(
                User.organization_id == org_id,
                User.is_active == True,
                User.role.in_([UserRole.SALES_AGENT, UserRole.SALES_MANAGER, UserRole.ORG_ADMIN])
            ).order_by(User.first_name)
        ).scalars().all()
