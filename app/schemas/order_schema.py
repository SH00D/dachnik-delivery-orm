from pydantic import BaseModel, ConfigDict, Field

from app.schemas.customer_schema import CustomerResponse
from app.schemas.delivery_schema import DeliveryResponse


class OrderBase(BaseModel):
    external_number: str = Field(..., min_length=1, max_length=64, description="Внешний номер заказа")
    customer_id: int = Field(..., gt=0, description="ID клиента")
    total_amount: float = Field(..., ge=0, description="Сумма заказа, руб.")
    total_weight_kg: float = Field(..., ge=0, description="Общий вес заказа, кг")
    max_length_m: float = Field(..., ge=0, description="Максимальная длина позиции, м")
    has_cut_items: bool = Field(default=False, description="Есть ли отрезные товары")
    is_paid: bool = Field(default=False, description="Оплачен ли заказ")
    status: str = Field(default="Новый", min_length=2, max_length=50, description="Статус заказа")


class OrderCreate(OrderBase):
    pass


class OrderUpdate(BaseModel):
    external_number: str = Field(..., min_length=1, max_length=64)
    customer_id: int = Field(..., gt=0)
    total_amount: float = Field(..., ge=0)
    total_weight_kg: float = Field(..., ge=0)
    max_length_m: float = Field(..., ge=0)
    has_cut_items: bool = False
    is_paid: bool = False
    status: str = Field(..., min_length=2, max_length=50)


class OrderPatch(BaseModel):
    total_amount: float | None = Field(default=None, ge=0)
    total_weight_kg: float | None = Field(default=None, ge=0)
    max_length_m: float | None = Field(default=None, ge=0)
    has_cut_items: bool | None = None
    is_paid: bool | None = None
    status: str | None = Field(default=None, min_length=2, max_length=50)


class OrderStatusUpdate(BaseModel):
    status: str = Field(..., min_length=2, max_length=50, description="Новый статус заказа")


class OrderResponse(OrderBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class OrderDetailResponse(OrderResponse):
    customer: CustomerResponse | None = None
    delivery: DeliveryResponse | None = None


class DeliveryCostBreakdown(BaseModel):
    order_id: int
    zone_name: str | None
    base_tariff: float
    loaders_surcharge: float
    floor_lift_surcharge: float
    cut_items_surcharge: float
    total_cost: float
    is_non_standard: bool
    note: str
