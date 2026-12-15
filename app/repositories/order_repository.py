from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Customer, Order


class OrderRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, order: Order) -> Order:
        self.session.add(order)
        self.session.commit()
        self.session.refresh(order)
        return order

    def get_by_id(self, order_id: int) -> Order | None:
        return self.session.get(Order, order_id)

    def get_by_external_number(self, number: str) -> Order | None:
        statement = select(Order).where(Order.external_number == number)
        return self.session.scalar(statement)

    def get_by_customer_vk_id(self, vk_id: str) -> list[Order]:
        statement = select(Order).join(Order.customer).where(Customer.vk_id == vk_id).order_by(Order.id)
        return list(self.session.scalars(statement).all())

    def get_non_standard_orders(self) -> list[Order]:
        statement = select(Order).where((Order.total_weight_kg > 1500) | (Order.max_length_m > 4))
        return list(self.session.scalars(statement).all())

    def update_status(self, order_id: int, new_status: str) -> Order | None:
        order = self.get_by_id(order_id)
        if order is None:
            return None
        order.status = new_status
        self.session.commit()
        self.session.refresh(order)
        return order

    def delete(self, order_id: int) -> bool:
        order = self.get_by_id(order_id)
        if order is None:
            return False
        self.session.delete(order)
        self.session.commit()
        return True
