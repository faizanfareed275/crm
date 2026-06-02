from typing import Generic, TypeVar, Type, Optional, List
from ..extensions import db

T = TypeVar("T", bound=db.Model)


class BaseRepository(Generic[T]):
    def __init__(self, model: Type[T]):
        self.model = model

    def get_by_id(self, entity_id: int) -> Optional[T]:
        return db.session.get(self.model, entity_id)

    def get_all(self) -> List[T]:
        return db.session.execute(db.select(self.model)).scalars().all()

    def save(self, entity: T) -> T:
        db.session.add(entity)
        db.session.commit()
        return entity

    def delete(self, entity: T) -> None:
        db.session.delete(entity)
        db.session.commit()

    def bulk_save(self, entities: List[T]) -> List[T]:
        for e in entities:
            db.session.add(e)
        db.session.commit()
        return entities
