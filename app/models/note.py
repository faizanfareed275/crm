from ..extensions import db
from .mixins import TimestampMixin, TenantMixin


class Note(TenantMixin, TimestampMixin, db.Model):
    __tablename__ = "notes"

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_by_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    lead_id = db.Column(db.Integer, db.ForeignKey("leads.id", ondelete="CASCADE"), nullable=True)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id", ondelete="CASCADE"), nullable=True)
    deal_id = db.Column(db.Integer, db.ForeignKey("deals.id", ondelete="CASCADE"), nullable=True)

    created_by = db.relationship("User", foreign_keys=[created_by_id], backref="authored_notes")

    def __repr__(self):
        return f"<Note {self.id}>"
