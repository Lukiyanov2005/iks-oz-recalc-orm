# -*- coding: utf-8 -*-
"""Репозиторий документов перерасчёта и записей журнала аудита."""

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.audit_log import AuditLog
from app.models.recalculation import Recalculation


class RecalculationRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, recalculation: Recalculation) -> Recalculation:
        self.session.add(recalculation)
        self.session.commit()
        self.session.refresh(recalculation)
        return recalculation

    def get_by_id(self, recalc_id: int) -> Recalculation | None:
        stmt = (
            select(Recalculation)
            .where(Recalculation.id == recalc_id)
            .options(selectinload(Recalculation.appeal), selectinload(Recalculation.audit_logs))
        )
        return self.session.scalars(stmt).first()

    def get_by_doc_number(self, doc_number: str) -> Recalculation | None:
        stmt = select(Recalculation).where(Recalculation.doc_number == doc_number)
        return self.session.scalars(stmt).first()

    def get_by_appeal_id(self, appeal_id: int) -> Recalculation | None:
        stmt = select(Recalculation).where(Recalculation.appeal_id == appeal_id)
        return self.session.scalars(stmt).first()

    def list_all(self, status: str | None = None) -> list[Recalculation]:
        stmt = select(Recalculation).options(selectinload(Recalculation.appeal))
        if status is not None:
            stmt = stmt.where(Recalculation.status == status)
        stmt = stmt.order_by(Recalculation.id)
        return list(self.session.scalars(stmt).all())

    def update(self, recalculation: Recalculation) -> Recalculation:
        self.session.commit()
        self.session.refresh(recalculation)
        return recalculation

    def add_audit_log(self, log: AuditLog) -> AuditLog:
        self.session.add(log)
        self.session.commit()
        self.session.refresh(log)
        return log

    def list_audit_logs(self, recalc_id: int | None = None) -> list[AuditLog]:
        stmt = select(AuditLog)
        if recalc_id is not None:
            stmt = stmt.where(AuditLog.recalculation_id == recalc_id)
        stmt = stmt.order_by(AuditLog.id)
        return list(self.session.scalars(stmt).all())
