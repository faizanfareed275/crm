from typing import Optional, List
from ..extensions import db
from ..models.organization import Organization
from .base import BaseRepository


class OrganizationRepository(BaseRepository[Organization]):
    def __init__(self):
        super().__init__(Organization)

    def get_by_slug(self, slug: str) -> Optional[Organization]:
        return db.session.execute(
            db.select(Organization).where(Organization.slug == slug)
        ).scalar_one_or_none()

    def get_active(self) -> List[Organization]:
        return db.session.execute(
            db.select(Organization).where(Organization.is_active == True).order_by(Organization.name)
        ).scalars().all()

    def slug_exists(self, slug: str, exclude_id: int = None) -> bool:
        q = db.select(Organization).where(Organization.slug == slug)
        if exclude_id:
            q = q.where(Organization.id != exclude_id)
        return db.session.execute(q).scalar_one_or_none() is not None

    def get_paginated(self, page: int, per_page: int, search: str = None):
        q = db.select(Organization).order_by(Organization.name)
        if search:
            q = q.where(Organization.name.ilike(f"%{search}%"))
        return db.paginate(q, page=page, per_page=per_page, error_out=False)
