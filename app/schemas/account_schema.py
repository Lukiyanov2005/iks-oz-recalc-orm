# -*- coding: utf-8 -*-
"""Pydantic v2 схемы для лицевых счетов."""

from pydantic import BaseModel, ConfigDict, Field


class AccountBase(BaseModel):
    account_number: str = Field(..., min_length=3, max_length=32, examples=["4401 2287"])
    owner_name: str = Field(..., min_length=2, max_length=200)
    address: str = Field(..., min_length=5, max_length=300)
    building_node: str = Field(..., min_length=2, max_length=64, examples=["МД-14-УЗЕЛ-1"])
    monthly_charge: float = Field(..., gt=0)
    volume_m3: float = Field(default=4.0, gt=0)
    tariff_per_m3: float = Field(default=250.0, gt=0)
    is_active: bool = True


class AccountCreate(AccountBase):
    pass


class AccountUpdate(BaseModel):
    owner_name: str | None = Field(default=None, min_length=2, max_length=200)
    address: str | None = Field(default=None, min_length=5, max_length=300)
    monthly_charge: float | None = Field(default=None, gt=0)
    volume_m3: float | None = Field(default=None, gt=0)
    tariff_per_m3: float | None = Field(default=None, gt=0)
    is_active: bool | None = None


class AccountRead(AccountBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
