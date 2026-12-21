# -*- coding: utf-8 -*-
"""ORM-модель почасового показания прибора учёта или эмулятора (readings-service)."""

from sqlalchemy import Boolean, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


class Reading(Base):
    __tablename__ = "readings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    building_node: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    measured_at: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    temperature_c: Mapped[float] = mapped_column(Float, nullable=False)
    source: Mapped[str] = mapped_column(String(32), default="meter", nullable=False)
    is_planned_outage: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    work_order_ref: Mapped[str | None] = mapped_column(String(64), nullable=True)
    is_accepted: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    reject_reason: Mapped[str | None] = mapped_column(String(200), nullable=True)

    def __repr__(self) -> str:
        return (
            f"<Reading id={self.id} node={self.building_node!r} "
            f"at={self.measured_at!r} temp={self.temperature_c}>"
        )
