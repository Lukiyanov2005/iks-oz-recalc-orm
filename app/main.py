# -*- coding: utf-8 -*-
"""Точка входа REST API FastAPI (ЛР №5) — ООО «ИКС Орехово-Зуево»."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.controllers import (
    account_router,
    appeal_router,
    reading_router,
    recalculation_router,
)
from app.services.exceptions import ConflictError, NotFoundError, ValidationError

app = FastAPI(
    title="ИС мониторинга качества ГВС и перерасчёта (ООО «ИКС Орехово-Зуево»)",
    description="REST API расчёта снижения платы по Приложению 1 к Правилам № 354 и приёма показаний (ВлГУ, ПИ-123, Лукиянов А.И.)",
    version="1.0.0",
)


@app.exception_handler(NotFoundError)
async def not_found_handler(_request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(ConflictError)
async def conflict_handler(_request: Request, exc: ConflictError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(ValidationError)
async def validation_handler(_request: Request, exc: ValidationError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


app.include_router(account_router)
app.include_router(appeal_router)
app.include_router(reading_router)
app.include_router(recalculation_router)


@app.get("/", tags=["Состояние сервиса"], summary="Проверка доступности API")
def health_check() -> dict[str, str]:
    return {
        "service": "iks-oz-recalc-api",
        "organization": "ООО «ИКС Орехово-Зуево»",
        "status": "ok",
        "version": "1.0.0",
    }
