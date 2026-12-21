# -*- coding: utf-8 -*-
"""Репозиторий для работы с лицевыми счетами."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.account import Account


class AccountRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, account: Account) -> Account:
        self.session.add(account)
        self.session.commit()
        self.session.refresh(account)
        return account

    def get_by_id(self, account_id: int) -> Account | None:
        return self.session.get(Account, account_id)

    def get_by_number(self, account_number: str) -> Account | None:
        stmt = select(Account).where(Account.account_number == account_number)
        return self.session.scalars(stmt).first()

    def list_all(self) -> list[Account]:
        stmt = select(Account).order_by(Account.id)
        return list(self.session.scalars(stmt).all())

    def update(self, account: Account) -> Account:
        self.session.commit()
        self.session.refresh(account)
        return account

    def delete(self, account_id: int) -> bool:
        account = self.get_by_id(account_id)
        if account is None:
            return False
        self.session.delete(account)
        self.session.commit()
        return True
