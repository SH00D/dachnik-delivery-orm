from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import DeliveryZone


class DeliveryZoneRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_all(self) -> list[DeliveryZone]:
        statement = select(DeliveryZone).order_by(DeliveryZone.id)
        return list(self.session.scalars(statement).all())

    def get_by_id(self, zone_id: int) -> DeliveryZone | None:
        return self.session.get(DeliveryZone, zone_id)

    def get_by_name(self, name: str) -> DeliveryZone | None:
        statement = select(DeliveryZone).where(DeliveryZone.name == name)
        return self.session.scalar(statement)

    def create(self, zone: DeliveryZone) -> DeliveryZone:
        self.session.add(zone)
        self.session.commit()
        self.session.refresh(zone)
        return zone

    def save(self, zone: DeliveryZone) -> DeliveryZone:
        self.session.commit()
        self.session.refresh(zone)
        return zone

    def delete(self, zone: DeliveryZone) -> None:
        self.session.delete(zone)
        self.session.commit()
