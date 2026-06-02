from datetime import datetime, timezone
from ..models.deal import Deal, DealStage
from ..repositories.deal_repository import DealRepository
from ..repositories.activity_repository import ActivityRepository
from ..extensions import db


class DealService:
    def __init__(self):
        self.deal_repo = DealRepository()
        self.activity_repo = ActivityRepository()

    def create(self, org_id: int, user_id: int, **kwargs) -> Deal:
        deal = Deal(organization_id=org_id, **kwargs)
        self.deal_repo.save(deal)
        self.activity_repo.log(org_id, user_id, "created", "deal", deal.id,
                               f"Deal '{deal.title}' created", deal_id=deal.id)
        return deal

    def update(self, deal: Deal, user_id: int, **kwargs) -> Deal:
        old_stage = deal.stage
        for key, value in kwargs.items():
            if hasattr(deal, key):
                setattr(deal, key, value)
        if deal.stage in (DealStage.CLOSED_WON, DealStage.CLOSED_LOST) and not deal.closed_at:
            deal.closed_at = datetime.now(timezone.utc)
        db.session.commit()
        stage_note = f" (moved to {deal.stage.value})" if deal.stage != old_stage else ""
        self.activity_repo.log(deal.organization_id, user_id, "updated", "deal", deal.id,
                               f"Deal '{deal.title}' updated{stage_note}", deal_id=deal.id)
        return deal

    def delete(self, deal: Deal, user_id: int):
        self.activity_repo.log(deal.organization_id, user_id, "deleted", "deal", deal.id,
                               f"Deal '{deal.title}' deleted")
        self.deal_repo.delete(deal)

    def get_paginated(self, org_id: int, page: int, per_page: int, **filters):
        return self.deal_repo.get_by_org(org_id, page, per_page, **filters)

    def get_by_id(self, org_id: int, deal_id: int):
        return self.deal_repo.get_by_org_and_id(org_id, deal_id)

    def get_pipeline(self, org_id: int):
        return self.deal_repo.get_pipeline(org_id)

    def get_stage_summary(self, org_id: int):
        return self.deal_repo.get_stage_summary(org_id)

    def get_total_revenue(self, org_id: int):
        return self.deal_repo.get_total_revenue(org_id)

    def get_all(self, org_id: int):
        return self.deal_repo.get_all_for_org(org_id)
