from fastapi import APIRouter, Depends, status

from app.dependencies import get_customer_service
from app.schemas.customer_schema import (
    CustomerCreate,
    CustomerPatch,
    CustomerResponse,
    CustomerUpdate,
)
from app.services.customer_service import CustomerService

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get("/", response_model=list[CustomerResponse], summary="Список клиентов")
def list_customers(service: CustomerService = Depends(get_customer_service)):
    return service.list_customers()


@router.get("/{customer_id}", response_model=CustomerResponse, summary="Клиент по ID")
def get_customer(
    customer_id: int,
    service: CustomerService = Depends(get_customer_service),
):
    return service.get_customer(customer_id)


@router.post(
    "/",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать клиента",
)
def create_customer(
    payload: CustomerCreate,
    service: CustomerService = Depends(get_customer_service),
):
    return service.create_customer(payload)


@router.put("/{customer_id}", response_model=CustomerResponse, summary="Полностью обновить клиента")
def update_customer(
    customer_id: int,
    payload: CustomerUpdate,
    service: CustomerService = Depends(get_customer_service),
):
    return service.update_customer(customer_id, payload)


@router.patch("/{customer_id}", response_model=CustomerResponse, summary="Частично обновить клиента")
def patch_customer(
    customer_id: int,
    payload: CustomerPatch,
    service: CustomerService = Depends(get_customer_service),
):
    return service.patch_customer(customer_id, payload)


@router.delete(
    "/{customer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить клиента",
)
def delete_customer(
    customer_id: int,
    service: CustomerService = Depends(get_customer_service),
) -> None:
    service.delete_customer(customer_id)
