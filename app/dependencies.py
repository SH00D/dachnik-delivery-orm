from collections.abc import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.repositories.customer_repository import CustomerRepository
from app.repositories.delivery_zone_repository import DeliveryZoneRepository
from app.repositories.order_repository import OrderRepository
from app.services.customer_service import CustomerService
from app.services.delivery_zone_service import DeliveryZoneService
from app.services.order_service import OrderService


def get_db() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_customer_service(db: Session = Depends(get_db)) -> CustomerService:
    return CustomerService(CustomerRepository(db))


def get_delivery_zone_service(db: Session = Depends(get_db)) -> DeliveryZoneService:
    return DeliveryZoneService(DeliveryZoneRepository(db))


def get_order_service(db: Session = Depends(get_db)) -> OrderService:
    return OrderService(
        order_repository=OrderRepository(db),
        customer_repository=CustomerRepository(db),
        zone_repository=DeliveryZoneRepository(db),
    )
