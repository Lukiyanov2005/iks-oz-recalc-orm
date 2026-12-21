# -*- coding: utf-8 -*-
"""Бизнес-логика управления лицевыми счетами."""

from app.models.account import Account
from app.repositories.account_repository import AccountRepository
from app.schemas.account_schema import AccountCreate, AccountUpdate
from app.services.exceptions import ConflictError, NotFoundError


class AccountService:
    def __init__(self, repo: AccountRepository) -> None:
        self.repo = repo

    def list_accounts(self) -> list[Account]:
        return self.repo.list_all()

    def get_account(self, account_id: int) -> Account:
        account = self.repo.get_by_id(account_id)
        if account is None:
            raise NotFoundError(f"Лицевой счёт id={account_id} не найден")
        return account

    def create_account(self, payload: AccountCreate) -> Account:
        if self.repo.get_by_number(payload.account_number) is not None:
            raise ConflictError(f"Лицевой счёт {payload.account_number} уже существует")
        account = Account(**payload.model_dump())
        return self.repo.create(account)

    def update_account(self, account_id: int, payload: AccountUpdate) -> Account:
        account = self.get_account(account_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(account, field, value)
        return self.repo.update(account)

    def delete_account(self, account_id: int) -> None:
        if not self.repo.delete(account_id):
            raise NotFoundError(f"Лицевой счёт id={account_id} не найден")
