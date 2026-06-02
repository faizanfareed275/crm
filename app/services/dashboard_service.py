from ..repositories.lead_repository import LeadRepository
from ..repositories.customer_repository import CustomerRepository
from ..repositories.deal_repository import DealRepository
from ..repositories.task_repository import TaskRepository
from ..repositories.activity_repository import ActivityRepository
from ..models.lead import LeadStatus
from ..models.deal import DealStage
from ..models.task import TaskStatus
from ..extensions import db


class DashboardService:
    def __init__(self):
        self.lead_repo = LeadRepository()
        self.customer_repo = CustomerRepository()
        self.deal_repo = DealRepository()
        self.task_repo = TaskRepository()
        self.activity_repo = ActivityRepository()

    def get_kpis(self, org_id: int) -> dict:
        total_leads = db.session.execute(
            db.select(db.func.count()).select_from(__import__('app.models.lead', fromlist=['Lead']).Lead)
            .where(__import__('app.models.lead', fromlist=['Lead']).Lead.organization_id == org_id)
        ).scalar() or 0

        from ..models.lead import Lead
        from ..models.customer import Customer
        from ..models.deal import Deal
        from ..models.task import Task

        total_leads = db.session.execute(
            db.select(db.func.count(Lead.id)).where(Lead.organization_id == org_id)
        ).scalar() or 0

        converted_leads = db.session.execute(
            db.select(db.func.count(Lead.id)).where(
                Lead.organization_id == org_id, Lead.status == LeadStatus.CONVERTED
            )
        ).scalar() or 0

        total_customers = db.session.execute(
            db.select(db.func.count(Customer.id)).where(Customer.organization_id == org_id)
        ).scalar() or 0

        open_deals = db.session.execute(
            db.select(db.func.count(Deal.id)).where(
                Deal.organization_id == org_id,
                Deal.stage.not_in([DealStage.CLOSED_WON, DealStage.CLOSED_LOST])
            )
        ).scalar() or 0

        total_revenue = self.deal_repo.get_total_revenue(org_id)

        pending_tasks = db.session.execute(
            db.select(db.func.count(Task.id)).where(
                Task.organization_id == org_id,
                Task.status == TaskStatus.PENDING
            )
        ).scalar() or 0

        conversion_rate = round((converted_leads / total_leads * 100), 1) if total_leads > 0 else 0

        return {
            "total_leads": total_leads,
            "converted_leads": converted_leads,
            "total_customers": total_customers,
            "open_deals": open_deals,
            "total_revenue": total_revenue,
            "pending_tasks": pending_tasks,
            "conversion_rate": conversion_rate,
        }

    def get_lead_status_chart(self, org_id: int) -> dict:
        counts = self.lead_repo.count_by_status(org_id)
        return counts

    def get_deal_stage_summary(self, org_id: int) -> list:
        return self.deal_repo.get_stage_summary(org_id)

    def get_recent_activity(self, org_id: int, limit: int = 15):
        return self.activity_repo.get_recent_by_org(org_id, limit)

    def get_task_summary(self, org_id: int) -> dict:
        return self.task_repo.count_by_status(org_id)
