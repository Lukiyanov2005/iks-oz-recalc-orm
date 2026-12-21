# -*- coding: utf-8 -*-
"""ORM-модель документа перерасчёта платы за ГВС по Правилам № 354."""

from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class Recalculation(Base):
    __tablename__ = "recalculations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    doc_number: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    appeal_id: Mapped[int] = mapped_column(
        ForeignKey("appeals.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    billing_period: Mapped[str] = mapped_column(String(16), nullable=False)
    norm_temp_c: Mapped[float] = mapped_column(Float, default=60.0, nullable=False)
    violation_hours: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    excluded_hours: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    reduction_percent: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    reduction_amount: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    original_charge: Mapped[float] = mapped_column(Float, nullable=False)
    final_charge: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(64), default="Черновик", nullable=False)
    act_number: Mapped[str | None] = mapped_column(String(64), nullable=True)
    approved_by: Mapped[str | None] = mapped_column(String(150), nullable=True)
    billing_tx_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)

    appeal: Mapped["Appeal"] = relationship(back_populates="recalculation")
    audit_logs: Mapped[list["AuditLog"]] = relationship(
        back_populates="recalculation",
    )

    def __repr__(self) -> str:
        return (
            f"<Recalculation id={self.id} doc={self.doc_number!r} "
            f"amount={self.reduction_amount} status={self.status!r}>"
        )
