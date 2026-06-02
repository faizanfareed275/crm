from ..models.customer import Customer
from ..repositories.customer_repository import CustomerRepository
from ..repositories.activity_repository import ActivityRepository
from ..extensions import db


class CustomerService:
    def __init__(self):
        self.customer_repo = CustomerRepository()
        self.activity_repo = ActivityRepository()

    def create(self, org_id: int, user_id: int, **kwargs) -> Customer:
        customer = Customer(organization_id=org_id, **kwargs)
        self.customer_repo.save(customer)
        self.activity_repo.log(org_id, user_id, "created", "customer", customer.id,
                               f"Customer {customer.full_name} created", customer_id=customer.id)
        return customer

    def update(self, customer: Customer, user_id: int, **kwargs) -> Customer:
        for key, value in kwargs.items():
            if hasattr(customer, key):
                setattr(customer, key, value)
        db.session.commit()
        self.activity_repo.log(customer.organization_id, user_id, "updated", "customer", customer.id,
                               f"Customer {customer.full_name} updated", customer_id=customer.id)
        return customer

    def delete(self, customer: Customer, user_id: int):
        self.activity_repo.log(customer.organization_id, user_id, "deleted", "customer", customer.id,
                               f"Customer {customer.full_name} deleted")
        self.customer_repo.delete(customer)

    def get_paginated(self, org_id: int, page: int, per_page: int, **filters):
        return self.customer_repo.get_by_org(org_id, page, per_page, **filters)

    def get_by_id(self, org_id: int, customer_id: int):
        return self.customer_repo.get_by_org_and_id(org_id, customer_id)

    def get_all(self, org_id: int):
        return self.customer_repo.get_all_for_org(org_id)
