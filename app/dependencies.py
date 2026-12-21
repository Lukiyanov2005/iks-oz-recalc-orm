# -*- coding: utf-8 -*-
"""Внедрение зависимостей (FastAPI Depends) для всех сервисов."""

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.repositories import (
    AccountRepository,
    AppealRepository,
    ReadingRepository,
    RecalculationRepository,
)
from app.services import (
    AccountService,
    AppealService,
    ReadingService,
    RecalculationService,
)


def get_account_service(db: Session = Depends(get_db)) -> AccountService:
    return AccountService(AccountRepository(db))


def get_appeal_service(db: Session = Depends(get_db)) -> AppealService:
    return AppealService(AppealRepository(db), AccountRepository(db))


def get_reading_service(db: Session = Depends(get_db)) -> ReadingService:
    return ReadingService(ReadingRepository(db))


def get_recalculation_service(db: Session = Depends(get_db)) -> RecalculationService:
    return RecalculationService(
        RecalculationRepository(db),
        AppealRepository(db),
        ReadingRepository(db),
    )
