from app.models import Delivery, Order
from app.repositories.customer_repository import CustomerRepository
from app.repositories.delivery_zone_repository import DeliveryZoneRepository
from app.repositories.order_repository import OrderRepository
from app.schemas.delivery_schema import DeliveryCreate
from app.schemas.order_schema import (
    DeliveryCostBreakdown,
    OrderCreate,
    OrderPatch,
    OrderUpdate,
)
from app.services.exceptions import BusinessRuleError, ConflictError, NotFoundError

ALLOWED_STATUSES = {
    "Новый",
    "На расчёте",
    "Подтверждён",
    "В сборке",
    "В доставке",
    "Доставлен",
    "Отменён",
}

LOADER_FEE = 500.0
FLOOR_FEE_WITHOUT_LIFT = 300.0
CUT_ITEMS_FEE = 350.0


class OrderService:
    def __init__(
        self,
        order_repository: OrderRepository,
        customer_repository: CustomerRepository,
        zone_repository: DeliveryZoneRepository,
    ) -> None:
        self.order_repository = order_repository
        self.customer_repository = customer_repository
        self.zone_repository = zone_repository

    def list_orders(
        self,
        status: str | None = None,
        is_paid: bool | None = None,
        with_relations: bool = False,
    ) -> list[Order]:
        if status is not None and status not in ALLOWED_STATUSES:
            raise BusinessRuleError(f"Недопустимый статус заказа: '{status}'")
        return self.order_repository.list_all(
            status=status,
            is_paid=is_paid,
            with_relations=with_relations,
        )

    def get_order(self, order_id: int, with_relations: bool = True) -> Order:
        order = self.order_repository.get_by_id(order_id, with_relations=with_relations)
        if order is None:
            raise NotFoundError(f"Заказ с id={order_id} не найден")
        return order

    def get_non_standard_orders(self) -> list[Order]:
        return self.order_repository.get_non_standard_orders()

    def create_order(self, payload: OrderCreate) -> Order:
        if payload.status not in ALLOWED_STATUSES:
            raise BusinessRuleError(f"Недопустимый статус заказа: '{payload.status}'")
        customer = self.customer_repository.get_by_id(payload.customer_id)
        if customer is None:
            raise NotFoundError(f"Клиент с id={payload.customer_id} не найден")
        existing = self.order_repository.get_by_external_number(payload.external_number)
        if existing is not None:
            raise ConflictError(
                f"Заказ с внешним номером '{payload.external_number}' уже существует"
            )
        order = Order(**payload.model_dump())
        return self.order_repository.create(order)

    def update_order(self, order_id: int, payload: OrderUpdate) -> Order:
        order = self.get_order(order_id, with_relations=False)
        if payload.status not in ALLOWED_STATUSES:
            raise BusinessRuleError(f"Недопустимый статус заказа: '{payload.status}'")
        customer = self.customer_repository.get_by_id(payload.customer_id)
        if customer is None:
            raise NotFoundError(f"Клиент с id={payload.customer_id} не найден")
        if payload.external_number != order.external_number:
            existing = self.order_repository.get_by_external_number(payload.external_number)
            if existing is not None and existing.id != order_id:
                raise ConflictError(
                    f"Заказ с внешним номером '{payload.external_number}' уже существует"
                )
        for field, value in payload.model_dump().items():
            setattr(order, field, value)
        return self.order_repository.save(order)

    def patch_order(self, order_id: int, payload: OrderPatch) -> Order:
        order = self.get_order(order_id, with_relations=False)
        updates = payload.model_dump(exclude_unset=True)
        if "status" in updates and updates["status"] not in ALLOWED_STATUSES:
            raise BusinessRuleError(f"Недопустимый статус заказа: '{updates['status']}'")
        for field, value in updates.items():
            setattr(order, field, value)
        return self.order_repository.save(order)

    def update_status(self, order_id: int, new_status: str) -> Order:
        if new_status not in ALLOWED_STATUSES:
            raise BusinessRuleError(
                f"Недопустимый статус '{new_status}'. Допустимые: {', '.join(sorted(ALLOWED_STATUSES))}"
            )
        order = self.order_repository.update_status(order_id, new_status)
        if order is None:
            raise NotFoundError(f"Заказ с id={order_id} не найден")
        return order

    def delete_order(self, order_id: int) -> None:
        deleted = self.order_repository.delete(order_id)
        if not deleted:
            raise NotFoundError(f"Заказ с id={order_id} не найден")

    def calculate_delivery_cost(
        self,
        order_id: int,
        zone_id: int | None,
        floor: int | None,
        has_freight_lift: bool,
        loaders_count: int,
    ) -> DeliveryCostBreakdown:
        order = self.get_order(order_id, with_relations=False)
        zone = None
        if zone_id is not None:
            zone = self.zone_repository.get_by_id(zone_id)
            if zone is None:
                raise NotFoundError(f"Зона доставки с id={zone_id} не найдена")

        base_tariff = zone.base_tariff if zone is not None else 0.0
        loaders_surcharge = loaders_count * LOADER_FEE
        floor_lift_surcharge = (
            max((floor - 1), 0) * FLOOR_FEE_WITHOUT_LIFT
            if floor is not None and floor > 1 and not has_freight_lift
            else 0.0
        )
        cut_items_surcharge = CUT_ITEMS_FEE if order.has_cut_items else 0.0
        total_cost = base_tariff + loaders_surcharge + floor_lift_surcharge + cut_items_surcharge

        is_non_standard = order.total_weight_kg > 1500 or order.max_length_m > 4
        if is_non_standard:
            note = "Нетиповой заказ (вес > 1500 кг или длина > 4 м): требуется согласование менеджера."
        else:
            note = "Стандартный расчёт доставки по выбранной зоне."

        return DeliveryCostBreakdown(
            order_id=order.id,
            zone_name=zone.name if zone is not None else None,
            base_tariff=base_tariff,
            loaders_surcharge=loaders_surcharge,
            floor_lift_surcharge=floor_lift_surcharge,
            cut_items_surcharge=cut_items_surcharge,
            total_cost=total_cost,
            is_non_standard=is_non_standard,
            note=note,
        )

    def create_delivery(self, order_id: int, payload: DeliveryCreate) -> Delivery:
        order = self.get_order(order_id, with_relations=True)
        if order.delivery is not None:
            raise ConflictError(f"Для заказа id={order_id} доставка уже оформлена")
        if payload.doc_number is not None:
            existing_doc = self.order_repository.get_delivery_by_doc_number(payload.doc_number)
            if existing_doc is not None:
                raise ConflictError(f"Документ доставки '{payload.doc_number}' уже существует")

        breakdown = self.calculate_delivery_cost(
            order_id=order_id,
            zone_id=payload.zone_id,
            floor=payload.floor,
            has_freight_lift=payload.has_freight_lift,
            loaders_count=payload.loaders_count,
        )

        delivery = Delivery(
            order_id=order.id,
            zone_id=payload.zone_id,
            address=payload.address,
            floor=payload.floor,
            has_freight_lift=payload.has_freight_lift,
            loaders_count=payload.loaders_count,
            calculated_cost=breakdown.total_cost,
            doc_number=payload.doc_number or f"ДЛ-{order.external_number}",
        )
        if breakdown.is_non_standard and order.status == "Новый":
            order.status = "На расчёте"
            self.order_repository.save(order)
        return self.order_repository.attach_delivery(delivery)
