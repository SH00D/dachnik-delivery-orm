from fastapi import APIRouter, Depends, Query, status

from app.dependencies import get_order_service
from app.schemas.delivery_schema import DeliveryCreate, DeliveryResponse
from app.schemas.order_schema import (
    DeliveryCostBreakdown,
    OrderCreate,
    OrderDetailResponse,
    OrderPatch,
    OrderResponse,
    OrderStatusUpdate,
    OrderUpdate,
)
from app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("/", response_model=list[OrderDetailResponse], summary="Список заказов")
def list_orders(
    status_filter: str | None = Query(
        default=None,
        alias="status",
        description="Фильтр по статусу заказа",
    ),
    is_paid: bool | None = Query(default=None, description="Фильтр по признаку оплаты"),
    with_relations: bool = Query(
        default=True,
        description="Подгрузить клиента и доставку (selectinload)",
    ),
    service: OrderService = Depends(get_order_service),
):
    return service.list_orders(
        status=status_filter,
        is_paid=is_paid,
        with_relations=with_relations,
    )


@router.get(
    "/non-standard",
    response_model=list[OrderDetailResponse],
    summary="Нетиповые заказы (> 1500 кг или > 4 м)",
)
def list_non_standard_orders(service: OrderService = Depends(get_order_service)):
    return service.get_non_standard_orders()


@router.get("/{order_id}", response_model=OrderDetailResponse, summary="Заказ по ID")
def get_order(
    order_id: int,
    service: OrderService = Depends(get_order_service),
):
    return service.get_order(order_id, with_relations=True)


@router.post(
    "/",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать заказ",
)
def create_order(
    payload: OrderCreate,
    service: OrderService = Depends(get_order_service),
):
    return service.create_order(payload)


@router.put("/{order_id}", response_model=OrderResponse, summary="Полностью обновить заказ")
def update_order(
    order_id: int,
    payload: OrderUpdate,
    service: OrderService = Depends(get_order_service),
):
    return service.update_order(order_id, payload)


@router.patch("/{order_id}", response_model=OrderResponse, summary="Частично обновить заказ")
def patch_order(
    order_id: int,
    payload: OrderPatch,
    service: OrderService = Depends(get_order_service),
):
    return service.patch_order(order_id, payload)


@router.patch(
    "/{order_id}/status",
    response_model=OrderResponse,
    summary="Изменить статус заказа",
)
def update_order_status(
    order_id: int,
    payload: OrderStatusUpdate,
    service: OrderService = Depends(get_order_service),
):
    return service.update_status(order_id, payload.status)


@router.get(
    "/{order_id}/calculate-delivery",
    response_model=DeliveryCostBreakdown,
    summary="Предварительный расчёт стоимости доставки",
)
def calculate_delivery(
    order_id: int,
    zone_id: int | None = Query(default=None, description="ID зоны доставки"),
    floor: int | None = Query(default=None, ge=1, le=200, description="Этаж подъёма"),
    has_freight_lift: bool = Query(default=False, description="Есть ли грузовой лифт"),
    loaders_count: int = Query(default=0, ge=0, le=20, description="Количество грузчиков"),
    service: OrderService = Depends(get_order_service),
):
    return service.calculate_delivery_cost(
        order_id=order_id,
        zone_id=zone_id,
        floor=floor,
        has_freight_lift=has_freight_lift,
        loaders_count=loaders_count,
    )


@router.post(
    "/{order_id}/delivery",
    response_model=DeliveryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Оформить доставку для заказа с авторасчётом стоимости",
)
def create_order_delivery(
    order_id: int,
    payload: DeliveryCreate,
    service: OrderService = Depends(get_order_service),
):
    return service.create_delivery(order_id, payload)


@router.delete(
    "/{order_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить заказ",
)
def delete_order(
    order_id: int,
    service: OrderService = Depends(get_order_service),
) -> None:
    service.delete_order(order_id)
