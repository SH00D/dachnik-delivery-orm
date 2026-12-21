from pydantic import BaseModel, ConfigDict, Field


class DeliveryZoneBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, description="Название зоны доставки")
    base_tariff: float = Field(..., ge=0, description="Базовый тариф доставки, руб.")
    polygon_geojson: str | None = Field(default=None, description="Полигон зоны в формате GeoJSON")


class DeliveryZoneCreate(DeliveryZoneBase):
    pass


class DeliveryZoneUpdate(DeliveryZoneBase):
    pass


class DeliveryZonePatch(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    base_tariff: float | None = Field(default=None, ge=0)
    polygon_geojson: str | None = None


class DeliveryZoneResponse(DeliveryZoneBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
