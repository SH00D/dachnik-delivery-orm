from pydantic import BaseModel, ConfigDict, Field


class DeliveryCreate(BaseModel):
    zone_id: int | None = Field(default=None, description="ID зоны доставки")
    address: str = Field(..., min_length=5, max_length=300, description="Адрес доставки")
    floor: int | None = Field(default=None, ge=1, le=200, description="Этаж подъёма")
    has_freight_lift: bool = Field(default=False, description="Есть ли грузовой лифт")
    loaders_count: int = Field(default=0, ge=0, le=20, description="Количество грузчиков")
    doc_number: str | None = Field(default=None, max_length=64, description="Номер накладной/документа")


class DeliveryResponse(BaseModel):
    id: int
    order_id: int
    zone_id: int | None
    address: str
    floor: int | None
    has_freight_lift: bool
    loaders_count: int
    calculated_cost: float
    doc_number: str | None

    model_config = ConfigDict(from_attributes=True)
