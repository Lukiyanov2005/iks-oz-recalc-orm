# -*- coding: utf-8 -*-
"""ORM-модель лицевого счёта плательщика."""

from sqlalchemy import Boolean, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    account_number: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    owner_name: Mapped[str] = mapped_column(String(200), nullable=False)
    address: Mapped[str] = mapped_column(String(300), nullable=False)
    building_node: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    monthly_charge: Mapped[float] = mapped_column(Float, nullable=False)
    volume_m3: Mapped[float] = mapped_column(Float, default=4.0, nullable=False)
    tariff_per_m3: Mapped[float] = mapped_column(Float, default=250.0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    appeals: Mapped[list["Appeal"]] = relationship(
        back_populates="account",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Account id={self.id} number={self.account_number!r} node={self.building_node!r}>"
