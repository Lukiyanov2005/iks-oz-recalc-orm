# -*- coding: utf-8 -*-
"""Контроллер обращений жителей (/appeals)."""

from fastapi import APIRouter, Depends, Query, Response, status

from app.dependencies import get_appeal_service
from app.schemas.appeal_schema import AppealCreate, AppealRead, AppealStatusUpdate
from app.services.appeal_service import AppealService

router = APIRouter(prefix="/appeals", tags=["Обращения жителей"])


@router.get("/", response_model=list[AppealRead], summary="Список обращений")
def list_appeals(
    appeal_status: str | None = Query(default=None, alias="status"),
    billing_period: str | None = Query(default=None),
    service: AppealService = Depends(get_appeal_service),
):
    return service.list_appeals(status=appeal_status, billing_period=billing_period)


@router.post("/", response_model=AppealRead, status_code=status.HTTP_201_CREATED, summary="Зарегистрировать обращение")
def create_appeal(payload: AppealCreate, service: AppealService = Depends(get_appeal_service)):
    return service.create_appeal(payload)


@router.get("/{appeal_id}", response_model=AppealRead, summary="Карточка обращения")
def get_appeal(appeal_id: int, service: AppealService = Depends(get_appeal_service)):
    return service.get_appeal(appeal_id)


@router.patch("/{appeal_id}/status", response_model=AppealRead, summary="Обновить статус обращения")
def update_appeal_status(
    appeal_id: int,
    payload: AppealStatusUpdate,
    service: AppealService = Depends(get_appeal_service),
):
    return service.update_status(appeal_id, payload)


@router.delete("/{appeal_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удалить обращение")
def delete_appeal(appeal_id: int, service: AppealService = Depends(get_appeal_service)):
    service.delete_appeal(appeal_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
