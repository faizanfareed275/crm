from ..extensions import db
from ..models.note import Note
from .base import BaseRepository


class NoteRepository(BaseRepository[Note]):
    def __init__(self):
        super().__init__(Note)

    def get_by_lead(self, org_id: int, lead_id: int):
        return db.session.execute(
            db.select(Note).where(Note.organization_id == org_id, Note.lead_id == lead_id)
            .order_by(Note.created_at.desc())
        ).scalars().all()

    def get_by_customer(self, org_id: int, customer_id: int):
        return db.session.execute(
            db.select(Note).where(Note.organization_id == org_id, Note.customer_id == customer_id)
            .order_by(Note.created_at.desc())
        ).scalars().all()

    def get_by_deal(self, org_id: int, deal_id: int):
        return db.session.execute(
            db.select(Note).where(Note.organization_id == org_id, Note.deal_id == deal_id)
            .order_by(Note.created_at.desc())
        ).scalars().all()
