from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Customer, Delivery, Order


class OrderRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_all(
        self,
        status: str | None = None,
        is_paid: bool | None = None,
        with_relations: bool = False,
    ) -> list[Order]:
        statement = select(Order).order_by(Order.id)
        if status is not None:
            statement = statement.where(Order.status == status)
        if is_paid is not None:
            statement = statement.where(Order.is_paid == is_paid)
        if with_relations:
            statement = statement.options(
                selectinload(Order.customer),
                selectinload(Order.delivery),
            )
        return list(self.session.scalars(statement).all())

    def create(self, order: Order) -> Order:
        self.session.add(order)
        self.session.commit()
        self.session.refresh(order)
        return order

    def save(self, order: Order) -> Order:
        self.session.commit()
        self.session.refresh(order)
        return order

    def get_by_id(self, order_id: int, with_relations: bool = False) -> Order | None:
        if not with_relations:
            return self.session.get(Order, order_id)
        statement = (
            select(Order)
            .where(Order.id == order_id)
            .options(
                selectinload(Order.customer),
                selectinload(Order.delivery),
            )
        )
        return self.session.scalar(statement)

    def get_by_external_number(self, number: str) -> Order | None:
        statement = select(Order).where(Order.external_number == number)
        return self.session.scalar(statement)

    def get_by_customer_vk_id(self, vk_id: str) -> list[Order]:
        statement = (
            select(Order)
            .join(Order.customer)
            .where(Customer.vk_id == vk_id)
            .order_by(Order.id)
        )
        return list(self.session.scalars(statement).all())

    def get_non_standard_orders(self) -> list[Order]:
        statement = (
            select(Order)
            .where((Order.total_weight_kg > 1500) | (Order.max_length_m > 4))
            .options(
                selectinload(Order.customer),
                selectinload(Order.delivery),
            )
            .order_by(Order.id)
        )
        return list(self.session.scalars(statement).all())

    def update_status(self, order_id: int, new_status: str) -> Order | None:
        order = self.get_by_id(order_id)
        if order is None:
            return None
        order.status = new_status
        self.session.commit()
        self.session.refresh(order)
        return order

    def attach_delivery(self, delivery: Delivery) -> Delivery:
        self.session.add(delivery)
        self.session.commit()
        self.session.refresh(delivery)
        return delivery

    def get_delivery_by_doc_number(self, doc_number: str) -> Delivery | None:
        statement = select(Delivery).where(Delivery.doc_number == doc_number)
        return self.session.scalar(statement)

    def delete(self, order_id: int) -> bool:
        order = self.get_by_id(order_id)
        if order is None:
            return False
        self.session.delete(order)
        self.session.commit()
        return True
