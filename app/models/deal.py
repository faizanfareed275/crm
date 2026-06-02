import enum
from ..extensions import db
from .mixins import TimestampMixin, TenantMixin


class DealStage(enum.Enum):
    PROSPECTING = "prospecting"
    QUALIFICATION = "qualification"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    CLOSED_WON = "closed_won"
    CLOSED_LOST = "closed_lost"


STAGE_ORDER = {
    DealStage.PROSPECTING: 1,
    DealStage.QUALIFICATION: 2,
    DealStage.PROPOSAL: 3,
    DealStage.NEGOTIATION: 4,
    DealStage.CLOSED_WON: 5,
    DealStage.CLOSED_LOST: 5,
}


class Deal(TenantMixin, TimestampMixin, db.Model):
    __tablename__ = "deals"
    __table_args__ = (
        db.Index("ix_deals_org_stage", "organization_id", "stage"),
    )

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    assigned_to_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    stage = db.Column(db.Enum(DealStage), default=DealStage.PROSPECTING, nullable=False)
    value = db.Column(db.Numeric(12, 2), nullable=True)
    probability = db.Column(db.Integer, default=0)
    expected_close_date = db.Column(db.Date, nullable=True)
    closed_at = db.Column(db.DateTime(timezone=True), nullable=True)
    description = db.Column(db.Text, nullable=True)

    activities = db.relationship("ActivityLog", backref="deal", lazy="dynamic",
                                 foreign_keys="ActivityLog.deal_id", cascade="all, delete-orphan")
    deal_notes = db.relationship("Note", backref="deal", lazy="dynamic",
                                 foreign_keys="Note.deal_id", cascade="all, delete-orphan")

    @property
    def is_won(self):
        return self.stage == DealStage.CLOSED_WON

    @property
    def is_lost(self):
        return self.stage == DealStage.CLOSED_LOST

    @property
    def is_open(self):
        return self.stage not in (DealStage.CLOSED_WON, DealStage.CLOSED_LOST)

    def __repr__(self):
        return f"<Deal {self.title}>"
