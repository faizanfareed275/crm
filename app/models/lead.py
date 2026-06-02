import enum
from ..extensions import db
from .mixins import TimestampMixin, TenantMixin


class LeadStatus(enum.Enum):
    NEW = "new"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    UNQUALIFIED = "unqualified"
    CONVERTED = "converted"


class LeadSource(enum.Enum):
    WEBSITE = "website"
    REFERRAL = "referral"
    SOCIAL_MEDIA = "social_media"
    EMAIL_CAMPAIGN = "email_campaign"
    COLD_CALL = "cold_call"
    EVENT = "event"
    ADVERTISEMENT = "advertisement"
    OTHER = "other"


class Lead(TenantMixin, TimestampMixin, db.Model):
    __tablename__ = "leads"
    __table_args__ = (
        db.Index("ix_leads_org_status", "organization_id", "status"),
        db.Index("ix_leads_org_assigned", "organization_id", "assigned_to_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(200), nullable=True)
    phone = db.Column(db.String(50), nullable=True)
    company = db.Column(db.String(200), nullable=True)
    job_title = db.Column(db.String(200), nullable=True)
    source = db.Column(db.Enum(LeadSource), default=LeadSource.OTHER)
    status = db.Column(db.Enum(LeadStatus), default=LeadStatus.NEW, nullable=False)
    assigned_to_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    estimated_value = db.Column(db.Numeric(12, 2), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    converted_at = db.Column(db.DateTime(timezone=True), nullable=True)
    converted_customer_id = db.Column(db.Integer, db.ForeignKey("customers.id", ondelete="SET NULL"), nullable=True)

    activities = db.relationship("ActivityLog", backref="lead", lazy="dynamic",
                                 foreign_keys="ActivityLog.lead_id", cascade="all, delete-orphan")
    lead_notes = db.relationship("Note", backref="lead", lazy="dynamic",
                                 foreign_keys="Note.lead_id", cascade="all, delete-orphan")

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __repr__(self):
        return f"<Lead {self.full_name}>"

    def to_dict(self):
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "company": self.company,
            "status": self.status.value,
            "source": self.source.value if self.source else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
