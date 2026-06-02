from ..extensions import db
from .mixins import TimestampMixin


class Organization(TimestampMixin, db.Model):
    __tablename__ = "organizations"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False, index=True)
    email = db.Column(db.String(200), nullable=True)
    phone = db.Column(db.String(50), nullable=True)
    address = db.Column(db.Text, nullable=True)
    website = db.Column(db.String(200), nullable=True)
    industry = db.Column(db.String(100), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    max_users = db.Column(db.Integer, default=50)
    plan = db.Column(db.String(50), default="free")

    users = db.relationship("User", backref="organization", lazy="dynamic", cascade="all, delete-orphan")
    leads = db.relationship("Lead", backref="organization", lazy="dynamic", cascade="all, delete-orphan")
    customers = db.relationship("Customer", backref="organization", lazy="dynamic", cascade="all, delete-orphan")
    deals = db.relationship("Deal", backref="organization", lazy="dynamic", cascade="all, delete-orphan")
    tasks = db.relationship("Task", backref="organization", lazy="dynamic", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Organization {self.name}>"

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "email": self.email,
            "is_active": self.is_active,
            "plan": self.plan,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
