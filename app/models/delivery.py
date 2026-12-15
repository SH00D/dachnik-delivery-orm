from sqlalchemy import Boolean, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Delivery(Base):
    __tablename__ = "deliveries"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"), unique=True, nullable=False)
    zone_id: Mapped[int | None] = mapped_column(ForeignKey("delivery_zones.id", ondelete="SET NULL"))
    address: Mapped[str] = mapped_column(String(300), nullable=False)
    floor: Mapped[int | None] = mapped_column(Integer)
    has_freight_lift: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    loaders_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    calculated_cost: Mapped[float] = mapped_column(Float, nullable=False)
    doc_number: Mapped[str | None] = mapped_column(String(64), unique=True)

    order: Mapped["Order"] = relationship(back_populates="delivery")
    zone: Mapped["DeliveryZone | None"] = relationship(back_populates="deliveries")
