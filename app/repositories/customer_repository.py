from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Customer


class CustomerRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_all(self) -> list[Customer]:
        statement = select(Customer).order_by(Customer.id)
        return list(self.session.scalars(statement).all())

    def get_by_id(self, customer_id: int) -> Customer | None:
        return self.session.get(Customer, customer_id)

    def get_by_vk_id(self, vk_id: str) -> Customer | None:
        statement = select(Customer).where(Customer.vk_id == vk_id)
        return self.session.scalar(statement)

    def create(self, customer: Customer) -> Customer:
        self.session.add(customer)
        self.session.commit()
        self.session.refresh(customer)
        return customer

    def save(self, customer: Customer) -> Customer:
        self.session.commit()
        self.session.refresh(customer)
        return customer

    def delete(self, customer: Customer) -> None:
        self.session.delete(customer)
        self.session.commit()
