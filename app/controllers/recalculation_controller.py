# -*- coding: utf-8 -*-
"""Контроллер расчёта, согласования и передачи перерасчёта в биллинг."""

from fastapi import APIRouter, Depends, Query, status

from app.dependencies import get_recalculation_service
from app.schemas.recalculation_schema import (
    BillingSendResult,
    RecalculationAction,
    RecalculationCalcResponse,
    RecalculationCreate,
    RecalculationRead,
)
from app.services.recalculation_service import RecalculationService

router = APIRouter(tags=["Перерасчёт платы за ГВС"])


@router.get(
    "/appeals/{appeal_id}/calculate-recalculation",
    response_model=RecalculationCalcResponse,
    summary="Предварительный расчёт снижения платы по Правилам № 354",
)
def calculate_preview(appeal_id: int, service: RecalculationService = Depends(get_recalculation_service)):
    return service.calculate_preview(appeal_id)


@router.post(
    "/appeals/{appeal_id}/recalculation",
    response_model=RecalculationRead,
    status_code=status.HTTP_201_CREATED,
    summary="Оформить документ перерасчёта и отправить на согласование",
)
def create_recalculation(
    appeal_id: int,
    payload: RecalculationCreate,
    service: RecalculationService = Depends(get_recalculation_service),
):
    return service.create_recalculation(appeal_id, payload)


@router.get("/recalculations/", response_model=list[RecalculationRead], summary="Список документов перерасчёта")
def list_recalculations(
    doc_status: str | None = Query(default=None, alias="status"),
    service: RecalculationService = Depends(get_recalculation_service),
):
    return service.list_recalculations(status=doc_status)


@router.get("/recalculations/{recalc_id}", response_model=RecalculationRead, summary="Карточка перерасчёта")
def get_recalculation(recalc_id: int, service: RecalculationService = Depends(get_recalculation_service)):
    return service.get_recalculation(recalc_id)


@router.post(
    "/recalculations/{recalc_id}/approve",
    response_model=RecalculationRead,
    summary="Согласовать перерасчёт (специалист по расчётам)",
)
def approve_recalculation(
    recalc_id: int,
    payload: RecalculationAction,
    service: RecalculationService = Depends(get_recalculation_service),
):
    return service.approve_recalculation(recalc_id, payload)


@router.post(
    "/recalculations/{recalc_id}/send-to-billing",
    response_model=BillingSendResult,
    summary="Идемпотентная передача перерасчёта в биллинг (REQ-08)",
)
def send_to_billing(
    recalc_id: int,
    service: RecalculationService = Depends(get_recalculation_service),
):
    return service.send_to_billing(recalc_id)
