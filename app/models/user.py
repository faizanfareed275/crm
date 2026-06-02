import enum
from flask_login import UserMixin
from ..extensions import db, login_manager
from .mixins import TimestampMixin


class UserRole(enum.Enum):
    SUPER_ADMIN = "super_admin"
    ORG_ADMIN = "org_admin"
    SALES_MANAGER = "sales_manager"
    SALES_AGENT = "sales_agent"


class User(UserMixin, TimestampMixin, db.Model):
    __tablename__ = "users"
    __table_args__ = (
        db.Index("ix_users_org_email", "organization_id", "email"),
    )

    id = db.Column(db.Integer, primary_key=True)
    organization_id = db.Column(db.Integer, db.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum(UserRole), default=UserRole.SALES_AGENT, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    avatar = db.Column(db.String(255), nullable=True)
    phone = db.Column(db.String(50), nullable=True)
    last_login = db.Column(db.DateTime(timezone=True), nullable=True)
    password_reset_token = db.Column(db.String(255), nullable=True)
    password_reset_expires = db.Column(db.DateTime(timezone=True), nullable=True)

    assigned_leads = db.relationship("Lead", foreign_keys="Lead.assigned_to_id", backref="assigned_to", lazy="dynamic")
    assigned_customers = db.relationship("Customer", foreign_keys="Customer.assigned_to_id", backref="assigned_to", lazy="dynamic")
    assigned_deals = db.relationship("Deal", foreign_keys="Deal.assigned_to_id", backref="assigned_to", lazy="dynamic")
    assigned_tasks = db.relationship("Task", foreign_keys="Task.assigned_to_id", backref="assigned_to", lazy="dynamic")

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def is_super_admin(self):
        return self.role == UserRole.SUPER_ADMIN

    @property
    def is_org_admin(self):
        return self.role in (UserRole.SUPER_ADMIN, UserRole.ORG_ADMIN)

    @property
    def is_manager(self):
        return self.role in (UserRole.SUPER_ADMIN, UserRole.ORG_ADMIN, UserRole.SALES_MANAGER)

    def __repr__(self):
        return f"<User {self.email}>"

    def to_dict(self):
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "role": self.role.value,
            "is_active": self.is_active,
        }


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))
