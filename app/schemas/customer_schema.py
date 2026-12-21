from pydantic import BaseModel, ConfigDict, Field


class CustomerBase(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=200, description="ФИО клиента")
    phone: str = Field(..., min_length=5, max_length=30, description="Номер телефона")
    vk_id: str = Field(..., min_length=1, max_length=64, description="Уникальный идентификатор VK")


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(CustomerBase):
    pass


class CustomerPatch(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=200)
    phone: str | None = Field(default=None, min_length=5, max_length=30)
    vk_id: str | None = Field(default=None, min_length=1, max_length=64)


class CustomerResponse(CustomerBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
