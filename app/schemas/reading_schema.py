# -*- coding: utf-8 -*-
"""Pydantic v2 схемы для показаний приборов учёта и эмулятора (readings-service)."""

from pydantic import BaseModel, ConfigDict, Field


class ReadingCreate(BaseModel):
    building_node: str = Field(..., min_length=2, max_length=64, examples=["МД-14-УЗЕЛ-1"])
    measured_at: str = Field(..., examples=["2026-04-13T10:00:00"])
    temperature_c: float = Field(..., ge=-20, le=130)
    source: str = Field(default="emulator", pattern=r"^(meter|emulator)$")
    is_planned_outage: bool = False
    work_order_ref: str | None = Field(default=None, max_length=64)


class ReadingRead(ReadingCreate):
    id: int
    is_accepted: bool
    reject_reason: str | None = None
    model_config = ConfigDict(from_attributes=True)
