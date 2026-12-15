from sqlalchemy import select

from app.db.database import SessionLocal
from app.models import Customer, Delivery, DeliveryZone, Order
from app.repositories import OrderRepository


def main() -> None:
    with SessionLocal() as session:
        repository = OrderRepository(session)

        customer = session.scalar(select(Customer).where(Customer.vk_id == "demo-vk-id"))
        if customer is None:
            customer = Customer(full_name="Иван Иванов", phone="+7 900 000-00-00", vk_id="demo-vk-id")
            session.add(customer)
            session.flush()

        zone = session.scalar(select(DeliveryZone).where(DeliveryZone.name == "Зона 4"))
        if zone is None:
            zone = DeliveryZone(name="Зона 4", base_tariff=1200, polygon_geojson=None)
            session.add(zone)
            session.flush()

        order = repository.get_by_external_number("18734")
        if order is None:
            order = repository.create(Order(
                external_number="18734",
                customer_id=customer.id,
                total_amount=12500,
                total_weight_kg=35,
                max_length_m=2.4,
                has_cut_items=False,
                is_paid=True,
                status="Новый",
            ))
            session.add(Delivery(
                order_id=order.id,
                zone_id=zone.id,
                address="Москва, ул. Примерная, д. 1",
                floor=2,
                has_freight_lift=False,
                loaders_count=0,
                calculated_cost=zone.base_tariff,
                doc_number="ДЛ-18734",
            ))
            session.commit()

        order = repository.get_by_external_number("18734")
        print(f"Найден заказ №{order.external_number}: статус «{order.status}»")
        repository.update_status(order.id, "Подтверждён")
        print(f"Новый статус: «{order.status}»")



if __name__ == "__main__":
    main()
