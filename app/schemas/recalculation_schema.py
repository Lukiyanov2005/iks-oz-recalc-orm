# -*- coding: utf-8 -*-
"""Pydantic v2 схемы для расчёта и согласования перерасчёта по Правилам № 354."""

from pydantic import BaseModel, ConfigDict, Field


class RecalculationInterval(BaseModel):
    interval: str
    temperature_c: float
    norm_temp_c: float = 60.0
    deviation_c: float
    tolerance_c: float
    excess_c: float
    hours: int
    percent_per_hour: float
    reduction_percent: float
    reduction_amount: float
    excluded: bool = False
    basis: str


class RecalculationCalcResponse(BaseModel):
    appeal_id: int
    appeal_number: str
    billing_period: str
    original_charge: float
    total_hours: int
    violation_hours: int
    excluded_hours: int
    reduction_percent: float
    reduction_amount: float
    final_charge: float
    is_violation_confirmed: bool
    capped_by_charge: bool = False
    intervals: list[RecalculationInterval]
    note: str


class RecalculationCreate(BaseModel):
    act_number: str | None = Field(default=None, max_length=64, examples=["Акт № 1187-К"])
    actor: str = Field(default="Смирнова Е.В. (Диспетчер АДС)", max_length=150)
    comment: str | None = None


class RecalculationAction(BaseModel):
    actor: str = Field(..., min_length=2, max_length=150)
    reason: str | None = Field(default=None, max_length=300)


class BillingSendResult(BaseModel):
    doc_number: str
    status: str
    billing_tx_id: str | None = None
    reduction_amount: float
    final_charge: float
    message: str


class RecalculationRead(BaseModel):
    id: int
    doc_number: str
    appeal_id: int
    billing_period: str
    norm_temp_c: float
    violation_hours: int
    excluded_hours: int
    reduction_percent: float
    reduction_amount: float
    original_charge: float
    final_charge: float
    status: str
    act_number: str | None = None
    approved_by: str | None = None
    billing_tx_id: str | None = None
    comment: str | None = None
    model_config = ConfigDict(from_attributes=True)
