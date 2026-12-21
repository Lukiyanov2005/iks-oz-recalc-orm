# -*- coding: utf-8 -*-
"""Контроллер лицевых счетов (/accounts)."""

from fastapi import APIRouter, Depends, Response, status

from app.dependencies import get_account_service
from app.schemas.account_schema import AccountCreate, AccountRead, AccountUpdate
from app.services.account_service import AccountService

router = APIRouter(prefix="/accounts", tags=["Лицевые счета"])


@router.get("/", response_model=list[AccountRead], summary="Список лицевых счетов")
def list_accounts(service: AccountService = Depends(get_account_service)):
    return service.list_accounts()


@router.post("/", response_model=AccountRead, status_code=status.HTTP_201_CREATED, summary="Создать лицевой счёт")
def create_account(payload: AccountCreate, service: AccountService = Depends(get_account_service)):
    return service.create_account(payload)


@router.get("/{account_id}", response_model=AccountRead, summary="Получить лицевой счёт по ID")
def get_account(account_id: int, service: AccountService = Depends(get_account_service)):
    return service.get_account(account_id)


@router.patch("/{account_id}", response_model=AccountRead, summary="Обновить лицевой счёт")
def update_account(account_id: int, payload: AccountUpdate, service: AccountService = Depends(get_account_service)):
    return service.update_account(account_id, payload)


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удалить лицевой счёт")
def delete_account(account_id: int, service: AccountService = Depends(get_account_service)):
    service.delete_account(account_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
