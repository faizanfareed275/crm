from ..extensions import db
from .mixins import TimestampMixin, TenantMixin


class Customer(TenantMixin, TimestampMixin, db.Model):
    __tablename__ = "customers"
    __table_args__ = (
        db.Index("ix_customers_org_assigned", "organization_id", "assigned_to_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(200), nullable=True)
    phone = db.Column(db.String(50), nullable=True)
    company = db.Column(db.String(200), nullable=True)
    job_title = db.Column(db.String(200), nullable=True)
    address = db.Column(db.Text, nullable=True)
    website = db.Column(db.String(200), nullable=True)
    assigned_to_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    total_revenue = db.Column(db.Numeric(12, 2), default=0)
    tags = db.Column(db.String(500), nullable=True)
    is_active = db.Column(db.Boolean, default=True)

    deals = db.relationship("Deal", backref="customer", lazy="dynamic", cascade="all, delete-orphan")
    activities = db.relationship("ActivityLog", backref="customer", lazy="dynamic",
                                 foreign_keys="ActivityLog.customer_id", cascade="all, delete-orphan")
    customer_notes = db.relationship("Note", backref="customer", lazy="dynamic",
                                     foreign_keys="Note.customer_id", cascade="all, delete-orphan")

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __repr__(self):
        return f"<Customer {self.full_name}>"
