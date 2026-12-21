# -*- coding: utf-8 -*-
"""Репозиторий обращений жителей и связанных документов перерасчёта."""

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.account import Account
from app.models.appeal import Appeal


class AppealRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, appeal: Appeal) -> Appeal:
        self.session.add(appeal)
        self.session.commit()
        self.session.refresh(appeal)
        return appeal

    def get_by_id(self, appeal_id: int) -> Appeal | None:
        stmt = (
            select(Appeal)
            .where(Appeal.id == appeal_id)
            .options(selectinload(Appeal.account), selectinload(Appeal.recalculation))
        )
        return self.session.scalars(stmt).first()

    def get_by_number(self, appeal_number: str) -> Appeal | None:
        stmt = (
            select(Appeal)
            .where(Appeal.appeal_number == appeal_number)
            .options(selectinload(Appeal.account), selectinload(Appeal.recalculation))
        )
        return self.session.scalars(stmt).first()

    def get_by_account_number(self, account_number: str) -> list[Appeal]:
        stmt = (
            select(Appeal)
            .join(Account, Appeal.account_id == Account.id)
            .where(Account.account_number == account_number)
            .options(selectinload(Appeal.account), selectinload(Appeal.recalculation))
            .order_by(Appeal.id)
        )
        return list(self.session.scalars(stmt).all())

    def list_all(self, status: str | None = None, billing_period: str | None = None) -> list[Appeal]:
        stmt = select(Appeal).options(selectinload(Appeal.account), selectinload(Appeal.recalculation))
        if status is not None:
            stmt = stmt.where(Appeal.status == status)
        if billing_period is not None:
            stmt = stmt.where(Appeal.billing_period == billing_period)
        stmt = stmt.order_by(Appeal.id)
        return list(self.session.scalars(stmt).all())

    def update_status(self, appeal_id: int, new_status: str) -> Appeal | None:
        appeal = self.get_by_id(appeal_id)
        if appeal is None:
            return None
        appeal.status = new_status
        self.session.commit()
        self.session.refresh(appeal)
        return appeal

    def delete(self, appeal_id: int) -> bool:
        appeal = self.get_by_id(appeal_id)
        if appeal is None:
            return False
        self.session.delete(appeal)
        self.session.commit()
        return True
