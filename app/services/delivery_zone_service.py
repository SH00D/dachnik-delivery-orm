from app.models import DeliveryZone
from app.repositories.delivery_zone_repository import DeliveryZoneRepository
from app.schemas.delivery_zone_schema import (
    DeliveryZoneCreate,
    DeliveryZonePatch,
    DeliveryZoneUpdate,
)
from app.services.exceptions import ConflictError, NotFoundError


class DeliveryZoneService:
    def __init__(self, repository: DeliveryZoneRepository) -> None:
        self.repository = repository

    def list_zones(self) -> list[DeliveryZone]:
        return self.repository.list_all()

    def get_zone(self, zone_id: int) -> DeliveryZone:
        zone = self.repository.get_by_id(zone_id)
        if zone is None:
            raise NotFoundError(f"Зона доставки с id={zone_id} не найдена")
        return zone

    def create_zone(self, payload: DeliveryZoneCreate) -> DeliveryZone:
        existing = self.repository.get_by_name(payload.name)
        if existing is not None:
            raise ConflictError(f"Зона доставки '{payload.name}' уже существует")
        zone = DeliveryZone(**payload.model_dump())
        return self.repository.create(zone)

    def update_zone(self, zone_id: int, payload: DeliveryZoneUpdate) -> DeliveryZone:
        zone = self.get_zone(zone_id)
        if payload.name != zone.name:
            existing = self.repository.get_by_name(payload.name)
            if existing is not None and existing.id != zone_id:
                raise ConflictError(f"Зона доставки '{payload.name}' уже существует")
        for field, value in payload.model_dump().items():
            setattr(zone, field, value)
        return self.repository.save(zone)

    def patch_zone(self, zone_id: int, payload: DeliveryZonePatch) -> DeliveryZone:
        zone = self.get_zone(zone_id)
        updates = payload.model_dump(exclude_unset=True)
        if "name" in updates and updates["name"] != zone.name:
            existing = self.repository.get_by_name(updates["name"])
            if existing is not None and existing.id != zone_id:
                raise ConflictError(f"Зона доставки '{updates['name']}' уже существует")
        for field, value in updates.items():
            setattr(zone, field, value)
        return self.repository.save(zone)

    def delete_zone(self, zone_id: int) -> None:
        zone = self.get_zone(zone_id)
        self.repository.delete(zone)
