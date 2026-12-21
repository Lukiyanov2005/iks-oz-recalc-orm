# -*- coding: utf-8 -*-
"""Контроллер приёмника показаний и эмулятора (readings-service, /readings)."""

from fastapi import APIRouter, Depends, Query, status

from app.dependencies import get_reading_service
from app.schemas.reading_schema import ReadingCreate, ReadingRead
from app.services.reading_service import ReadingService

router = APIRouter(prefix="/readings", tags=["Показания приборов (readings-service)"])


@router.get("/", response_model=list[ReadingRead], summary="Журнал всех показаний")
def list_readings(
    building_node: str | None = Query(default=None),
    service: ReadingService = Depends(get_reading_service),
):
    return service.list_readings(building_node=building_node)


@router.get("/violations", response_model=list[ReadingRead], summary="Выборка нарушений температуры ГВС")
def list_violations(
    building_node: str | None = Query(default=None),
    threshold_c: float = Query(default=57.0),
    service: ReadingService = Depends(get_reading_service),
):
    return service.list_violations(building_node=building_node, threshold_c=threshold_c)


@router.get("/rejected", response_model=list[ReadingRead], summary="Журнал отклонённых пакетов (EC-5)")
def list_rejected(
    building_node: str | None = Query(default=None),
    service: ReadingService = Depends(get_reading_service),
):
    return service.list_rejected(building_node=building_node)


@router.post("/", response_model=ReadingRead, status_code=status.HTTP_201_CREATED, summary="Принять пакет показаний")
def ingest_reading(payload: ReadingCreate, service: ReadingService = Depends(get_reading_service)):
    return service.ingest_reading(payload)
