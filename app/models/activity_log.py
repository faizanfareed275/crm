from ..extensions import db
from .mixins import TimestampMixin, TenantMixin


class ActivityLog(TenantMixin, TimestampMixin, db.Model):
    __tablename__ = "activity_logs"
    __table_args__ = (
        db.Index("ix_activity_org_created", "organization_id", "created_at"),
    )

    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(200), nullable=False)
    entity_type = db.Column(db.String(50), nullable=False)
    entity_id = db.Column(db.Integer, nullable=True)
    description = db.Column(db.Text, nullable=True)
    performed_by_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    lead_id = db.Column(db.Integer, db.ForeignKey("leads.id", ondelete="CASCADE"), nullable=True)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id", ondelete="CASCADE"), nullable=True)
    deal_id = db.Column(db.Integer, db.ForeignKey("deals.id", ondelete="CASCADE"), nullable=True)

    performed_by = db.relationship("User", foreign_keys=[performed_by_id])

    def __repr__(self):
        return f"<ActivityLog {self.action}>"
