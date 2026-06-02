from datetime import datetime, timezone
from ..models.lead import Lead, LeadStatus, LeadSource
from ..models.customer import Customer
from ..repositories.lead_repository import LeadRepository
from ..repositories.customer_repository import CustomerRepository
from ..repositories.activity_repository import ActivityRepository
from ..extensions import db


class LeadService:
    def __init__(self):
        self.lead_repo = LeadRepository()
        self.customer_repo = CustomerRepository()
        self.activity_repo = ActivityRepository()

    def create(self, org_id: int, user_id: int, **kwargs) -> Lead:
        lead = Lead(organization_id=org_id, **kwargs)
        self.lead_repo.save(lead)
        self.activity_repo.log(org_id, user_id, "created", "lead", lead.id,
                               f"Lead {lead.full_name} created", lead_id=lead.id)
        return lead

    def update(self, lead: Lead, user_id: int, **kwargs) -> Lead:
        for key, value in kwargs.items():
            if hasattr(lead, key):
                setattr(lead, key, value)
        db.session.commit()
        self.activity_repo.log(lead.organization_id, user_id, "updated", "lead", lead.id,
                               f"Lead {lead.full_name} updated", lead_id=lead.id)
        return lead

    def delete(self, lead: Lead, user_id: int):
        self.activity_repo.log(lead.organization_id, user_id, "deleted", "lead", lead.id,
                               f"Lead {lead.full_name} deleted")
        self.lead_repo.delete(lead)

    def convert_to_customer(self, lead: Lead, user_id: int) -> Customer:
        customer = Customer(
            organization_id=lead.organization_id,
            first_name=lead.first_name,
            last_name=lead.last_name,
            email=lead.email,
            phone=lead.phone,
            company=lead.company,
            job_title=lead.job_title,
            assigned_to_id=lead.assigned_to_id,
        )
        self.customer_repo.save(customer)
        lead.status = LeadStatus.CONVERTED
        lead.converted_at = datetime.now(timezone.utc)
        lead.converted_customer_id = customer.id
        db.session.commit()
        self.activity_repo.log(lead.organization_id, user_id, "converted", "lead", lead.id,
                               f"Lead {lead.full_name} converted to customer", lead_id=lead.id, customer_id=customer.id)
        return customer

    def get_paginated(self, org_id: int, page: int, per_page: int, **filters):
        return self.lead_repo.get_by_org(org_id, page, per_page, **filters)

    def get_by_id(self, org_id: int, lead_id: int):
        return self.lead_repo.get_by_org_and_id(org_id, lead_id)

    def get_status_counts(self, org_id: int):
        return self.lead_repo.count_by_status(org_id)

    def get_source_counts(self, org_id: int):
        return self.lead_repo.count_by_source(org_id)

    def get_all(self, org_id: int):
        return self.lead_repo.get_all_for_org(org_id)
