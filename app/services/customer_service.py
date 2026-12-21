from app.models import Customer
from app.repositories.customer_repository import CustomerRepository
from app.schemas.customer_schema import CustomerCreate, CustomerPatch, CustomerUpdate
from app.services.exceptions import ConflictError, NotFoundError


class CustomerService:
    def __init__(self, repository: CustomerRepository) -> None:
        self.repository = repository

    def list_customers(self) -> list[Customer]:
        return self.repository.list_all()

    def get_customer(self, customer_id: int) -> Customer:
        customer = self.repository.get_by_id(customer_id)
        if customer is None:
            raise NotFoundError(f"Клиент с id={customer_id} не найден")
        return customer

    def create_customer(self, payload: CustomerCreate) -> Customer:
        existing = self.repository.get_by_vk_id(payload.vk_id)
        if existing is not None:
            raise ConflictError(f"Клиент с vk_id='{payload.vk_id}' уже существует")
        customer = Customer(**payload.model_dump())
        return self.repository.create(customer)

    def update_customer(self, customer_id: int, payload: CustomerUpdate) -> Customer:
        customer = self.get_customer(customer_id)
        if payload.vk_id != customer.vk_id:
            existing = self.repository.get_by_vk_id(payload.vk_id)
            if existing is not None and existing.id != customer_id:
                raise ConflictError(f"Клиент с vk_id='{payload.vk_id}' уже существует")
        for field, value in payload.model_dump().items():
            setattr(customer, field, value)
        return self.repository.save(customer)

    def patch_customer(self, customer_id: int, payload: CustomerPatch) -> Customer:
        customer = self.get_customer(customer_id)
        updates = payload.model_dump(exclude_unset=True)
        if "vk_id" in updates and updates["vk_id"] != customer.vk_id:
            existing = self.repository.get_by_vk_id(updates["vk_id"])
            if existing is not None and existing.id != customer_id:
                raise ConflictError(f"Клиент с vk_id='{updates['vk_id']}' уже существует")
        for field, value in updates.items():
            setattr(customer, field, value)
        return self.repository.save(customer)

    def delete_customer(self, customer_id: int) -> None:
        customer = self.get_customer(customer_id)
        self.repository.delete(customer)
