from fastapi import APIRouter, Depends, status

from app.dependencies import get_delivery_zone_service
from app.schemas.delivery_zone_schema import (
    DeliveryZoneCreate,
    DeliveryZonePatch,
    DeliveryZoneResponse,
    DeliveryZoneUpdate,
)
from app.services.delivery_zone_service import DeliveryZoneService

router = APIRouter(prefix="/zones", tags=["delivery-zones"])


@router.get("/", response_model=list[DeliveryZoneResponse], summary="Список зон доставки")
def list_zones(service: DeliveryZoneService = Depends(get_delivery_zone_service)):
    return service.list_zones()


@router.get("/{zone_id}", response_model=DeliveryZoneResponse, summary="Зона доставки по ID")
def get_zone(
    zone_id: int,
    service: DeliveryZoneService = Depends(get_delivery_zone_service),
):
    return service.get_zone(zone_id)


@router.post(
    "/",
    response_model=DeliveryZoneResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать зону доставки",
)
def create_zone(
    payload: DeliveryZoneCreate,
    service: DeliveryZoneService = Depends(get_delivery_zone_service),
):
    return service.create_zone(payload)


@router.put("/{zone_id}", response_model=DeliveryZoneResponse, summary="Полностью обновить зону")
def update_zone(
    zone_id: int,
    payload: DeliveryZoneUpdate,
    service: DeliveryZoneService = Depends(get_delivery_zone_service),
):
    return service.update_zone(zone_id, payload)


@router.patch("/{zone_id}", response_model=DeliveryZoneResponse, summary="Частично обновить зону")
def patch_zone(
    zone_id: int,
    payload: DeliveryZonePatch,
    service: DeliveryZoneService = Depends(get_delivery_zone_service),
):
    return service.patch_zone(zone_id, payload)


@router.delete(
    "/{zone_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить зону доставки",
)
def delete_zone(
    zone_id: int,
    service: DeliveryZoneService = Depends(get_delivery_zone_service),
) -> None:
    service.delete_zone(zone_id)
