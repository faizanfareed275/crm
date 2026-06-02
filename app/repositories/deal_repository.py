from typing import Optional
from ..extensions import db
from ..models.deal import Deal, DealStage
from .base import BaseRepository


class DealRepository(BaseRepository[Deal]):
    def __init__(self):
        super().__init__(Deal)

    def get_by_org(self, org_id: int, page: int, per_page: int, search: str = None, stage: str = None, assigned_to: int = None):
        q = db.select(Deal).where(Deal.organization_id == org_id).order_by(Deal.created_at.desc())
        if search:
            q = q.where(Deal.title.ilike(f"%{search}%"))
        if stage:
            try:
                q = q.where(Deal.stage == DealStage(stage))
            except ValueError:
                pass
        if assigned_to:
            q = q.where(Deal.assigned_to_id == assigned_to)
        return db.paginate(q, page=page, per_page=per_page, error_out=False)

    def get_by_org_and_id(self, org_id: int, deal_id: int) -> Optional[Deal]:
        return db.session.execute(
            db.select(Deal).where(Deal.organization_id == org_id, Deal.id == deal_id)
        ).scalar_one_or_none()

    def get_pipeline(self, org_id: int):
        return db.session.execute(
            db.select(Deal).where(
                Deal.organization_id == org_id,
                Deal.stage.not_in([DealStage.CLOSED_WON, DealStage.CLOSED_LOST])
            ).order_by(Deal.value.desc())
        ).scalars().all()

    def get_stage_summary(self, org_id: int) -> list:
        rows = db.session.execute(
            db.select(Deal.stage, db.func.count(Deal.id), db.func.sum(Deal.value))
            .where(Deal.organization_id == org_id)
            .group_by(Deal.stage)
        ).all()
        return [{"stage": r[0].value, "count": r[1], "value": float(r[2] or 0)} for r in rows]

    def get_total_revenue(self, org_id: int) -> float:
        result = db.session.execute(
            db.select(db.func.sum(Deal.value)).where(
                Deal.organization_id == org_id, Deal.stage == DealStage.CLOSED_WON
            )
        ).scalar()
        return float(result or 0)

    def get_all_for_org(self, org_id: int):
        return db.session.execute(
            db.select(Deal).where(Deal.organization_id == org_id).order_by(Deal.created_at.desc())
        ).scalars().all()
