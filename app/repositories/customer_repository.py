from typing import Optional
from ..extensions import db
from ..models.customer import Customer
from .base import BaseRepository


class CustomerRepository(BaseRepository[Customer]):
    def __init__(self):
        super().__init__(Customer)

    def get_by_org(self, org_id: int, page: int, per_page: int, search: str = None, assigned_to: int = None):
        q = db.select(Customer).where(Customer.organization_id == org_id).order_by(Customer.first_name)
        if search:
            q = q.where(
                db.or_(
                    Customer.first_name.ilike(f"%{search}%"),
                    Customer.last_name.ilike(f"%{search}%"),
                    Customer.email.ilike(f"%{search}%"),
                    Customer.company.ilike(f"%{search}%"),
                )
            )
        if assigned_to:
            q = q.where(Customer.assigned_to_id == assigned_to)
        return db.paginate(q, page=page, per_page=per_page, error_out=False)

    def get_by_org_and_id(self, org_id: int, customer_id: int) -> Optional[Customer]:
        return db.session.execute(
            db.select(Customer).where(Customer.organization_id == org_id, Customer.id == customer_id)
        ).scalar_one_or_none()

    def get_all_for_org(self, org_id: int):
        return db.session.execute(
            db.select(Customer).where(Customer.organization_id == org_id).order_by(Customer.first_name)
        ).scalars().all()

    def count_by_org(self, org_id: int) -> int:
        return db.session.execute(
            db.select(db.func.count(Customer.id)).where(Customer.organization_id == org_id)
        ).scalar()
