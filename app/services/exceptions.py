# -*- coding: utf-8 -*-
"""Доменные исключения слоя бизнес-логики."""


class DomainError(Exception):
    """Базовое исключение предметной области."""


class NotFoundError(DomainError):
    """Сущность не найдена (HTTP 404)."""


class ConflictError(DomainError):
    """Конфликт уникальности или состояния (HTTP 409)."""


class ValidationError(DomainError):
    """Нарушение бизнес-правила (HTTP 400)."""
