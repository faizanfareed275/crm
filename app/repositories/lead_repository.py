from typing import Optional
from ..extensions import db
from ..models.lead import Lead, LeadStatus, LeadSource
from .base import BaseRepository


class LeadRepository(BaseRepository[Lead]):
    def __init__(self):
        super().__init__(Lead)

    def get_by_org(self, org_id: int, page: int, per_page: int, search: str = None, status: str = None, assigned_to: int = None):
        q = db.select(Lead).where(Lead.organization_id == org_id).order_by(Lead.created_at.desc())
        if search:
            q = q.where(
                db.or_(
                    Lead.first_name.ilike(f"%{search}%"),
                    Lead.last_name.ilike(f"%{search}%"),
                    Lead.email.ilike(f"%{search}%"),
                    Lead.company.ilike(f"%{search}%"),
                )
            )
        if status:
            try:
                q = q.where(Lead.status == LeadStatus(status))
            except ValueError:
                pass
        if assigned_to:
            q = q.where(Lead.assigned_to_id == assigned_to)
        return db.paginate(q, page=page, per_page=per_page, error_out=False)

    def get_by_org_and_id(self, org_id: int, lead_id: int) -> Optional[Lead]:
        return db.session.execute(
            db.select(Lead).where(Lead.organization_id == org_id, Lead.id == lead_id)
        ).scalar_one_or_none()

    def count_by_status(self, org_id: int) -> dict:
        rows = db.session.execute(
            db.select(Lead.status, db.func.count(Lead.id))
            .where(Lead.organization_id == org_id)
            .group_by(Lead.status)
        ).all()
        return {row[0].value: row[1] for row in rows}

    def count_by_source(self, org_id: int) -> dict:
        rows = db.session.execute(
            db.select(Lead.source, db.func.count(Lead.id))
            .where(Lead.organization_id == org_id)
            .group_by(Lead.source)
        ).all()
        return {(row[0].value if row[0] else "other"): row[1] for row in rows}

    def get_all_for_org(self, org_id: int):
        return db.session.execute(
            db.select(Lead).where(Lead.organization_id == org_id).order_by(Lead.created_at.desc())
        ).scalars().all()
