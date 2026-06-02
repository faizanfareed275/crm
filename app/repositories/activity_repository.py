from ..extensions import db
from ..models.activity_log import ActivityLog
from .base import BaseRepository


class ActivityRepository(BaseRepository[ActivityLog]):
    def __init__(self):
        super().__init__(ActivityLog)

    def get_recent_by_org(self, org_id: int, limit: int = 20):
        return db.session.execute(
            db.select(ActivityLog).where(ActivityLog.organization_id == org_id)
            .order_by(ActivityLog.created_at.desc())
            .limit(limit)
        ).scalars().all()

    def log(self, org_id: int, user_id: int, action: str, entity_type: str,
            entity_id: int = None, description: str = None,
            lead_id: int = None, customer_id: int = None, deal_id: int = None) -> ActivityLog:
        entry = ActivityLog(
            organization_id=org_id,
            performed_by_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            description=description,
            lead_id=lead_id,
            customer_id=customer_id,
            deal_id=deal_id,
        )
        db.session.add(entry)
        db.session.commit()
        return entry
