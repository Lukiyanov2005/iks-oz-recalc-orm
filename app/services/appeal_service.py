# -*- coding: utf-8 -*-
"""Бизнес-логика обработки обращений жителей (UC-01)."""

from app.models.appeal import Appeal
from app.repositories.account_repository import AccountRepository
from app.repositories.appeal_repository import AppealRepository
from app.schemas.appeal_schema import AppealCreate, AppealStatusUpdate
from app.services.exceptions import ConflictError, NotFoundError, ValidationError

ALLOWED_APPEAL_STATUSES = {
    "Зарегистрировано",
    "В проверке",
    "На согласовании",
    "На доработке",
    "Перерасчёт выполнен",
    "Закрыто с основанием",
}


class AppealService:
    def __init__(self, appeal_repo: AppealRepository, account_repo: AccountRepository) -> None:
        self.appeal_repo = appeal_repo
        self.account_repo = account_repo

    def list_appeals(self, status: str | None = None, billing_period: str | None = None) -> list[Appeal]:
        return self.appeal_repo.list_all(status=status, billing_period=billing_period)

    def get_appeal(self, appeal_id: int) -> Appeal:
        appeal = self.appeal_repo.get_by_id(appeal_id)
        if appeal is None:
            raise NotFoundError(f"Обращение id={appeal_id} не найдено")
        return appeal

    def create_appeal(self, payload: AppealCreate) -> Appeal:
        if self.appeal_repo.get_by_number(payload.appeal_number) is not None:
            raise ConflictError(f"Обращение {payload.appeal_number} уже зарегистрировано")
        account = self.account_repo.get_by_id(payload.account_id)
        if account is None:
            raise NotFoundError(f"Лицевой счёт id={payload.account_id} не найден")
        if not account.is_active:
            raise ValidationError("Лицевой счёт закрыт: регистрация обращения невозможна (EC-1)")
        if payload.period_end <= payload.period_start:
            raise ValidationError("Окончание периода нарушения должно быть позже начала")
        appeal = Appeal(**payload.model_dump(), status="Зарегистрировано")
        return self.appeal_repo.create(appeal)

    def update_status(self, appeal_id: int, payload: AppealStatusUpdate) -> Appeal:
        if payload.status not in ALLOWED_APPEAL_STATUSES:
            raise ValidationError(
                f"Недопустимый статус '{payload.status}'. Разрешены: {sorted(ALLOWED_APPEAL_STATUSES)}"
            )
        appeal = self.appeal_repo.update_status(appeal_id, payload.status)
        if appeal is None:
            raise NotFoundError(f"Обращение id={appeal_id} не найдено")
        return appeal

    def delete_appeal(self, appeal_id: int) -> None:
        if not self.appeal_repo.delete(appeal_id):
            raise NotFoundError(f"Обращение id={appeal_id} не найдено")
