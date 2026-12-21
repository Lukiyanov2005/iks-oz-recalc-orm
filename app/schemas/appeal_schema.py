# -*- coding: utf-8 -*-
"""Pydantic v2 схемы для обращений жителей."""

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.account_schema import AccountRead


class AppealBase(BaseModel):
    appeal_number: str = Field(..., min_length=3, max_length=64, examples=["ОБР-2026-04-1188"])
    account_id: int = Field(..., gt=0)
    service_type: str = Field(default="ГВС", max_length=64)
    billing_period: str = Field(..., pattern=r"^\d{4}-\d{2}$", examples=["2026-04"])
    period_start: str = Field(..., examples=["2026-04-12T18:00:00"])
    period_end: str = Field(..., examples=["2026-04-13T09:00:00"])
    description: str | None = None


class AppealCreate(AppealBase):
    pass


class AppealStatusUpdate(BaseModel):
    status: str = Field(..., min_length=2, max_length=64)
    actor: str = Field(default="Диспетчер АДС", max_length=150)
    reason: str | None = Field(default=None, max_length=300)


class AppealRead(AppealBase):
    id: int
    status: str
    account: AccountRead | None = None
    model_config = ConfigDict(from_attributes=True)
