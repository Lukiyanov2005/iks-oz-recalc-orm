# -*- coding: utf-8 -*-
"""Репозиторий почасовых показаний приборов учёта и эмулятора (readings-service)."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.reading import Reading


class ReadingRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, reading: Reading) -> Reading:
        self.session.add(reading)
        self.session.commit()
        self.session.refresh(reading)
        return reading

    def get_by_id(self, reading_id: int) -> Reading | None:
        return self.session.get(Reading, reading_id)

    def get_last_accepted(self, building_node: str) -> Reading | None:
        stmt = (
            select(Reading)
            .where(Reading.building_node == building_node, Reading.is_accepted.is_(True))
            .order_by(Reading.measured_at.desc())
            .limit(1)
        )
        return self.session.scalars(stmt).first()

    def list_for_period(
        self,
        building_node: str,
        start_iso: str,
        end_iso: str,
        only_accepted: bool = True,
    ) -> list[Reading]:
        stmt = (
            select(Reading)
            .where(
                Reading.building_node == building_node,
                Reading.measured_at >= start_iso,
                Reading.measured_at < end_iso,
            )
            .order_by(Reading.measured_at)
        )
        if only_accepted:
            stmt = stmt.where(Reading.is_accepted.is_(True))
        return list(self.session.scalars(stmt).all())

    def list_violations(self, building_node: str | None = None, threshold_c: float = 57.0) -> list[Reading]:
        """Выбирает принятые показания ниже порогового значения (упрощённый фильтр дневного допуска)."""
        stmt = select(Reading).where(
            Reading.is_accepted.is_(True),
            Reading.is_planned_outage.is_(False),
            Reading.temperature_c < threshold_c,
        )
        if building_node is not None:
            stmt = stmt.where(Reading.building_node == building_node)
        stmt = stmt.order_by(Reading.measured_at)
        return list(self.session.scalars(stmt).all())

    def list_rejected(self, building_node: str | None = None) -> list[Reading]:
        """Журнал отклонённых приёмником пакетов (EC-5 / REQ-18)."""
        stmt = select(Reading).where(Reading.is_accepted.is_(False))
        if building_node is not None:
            stmt = stmt.where(Reading.building_node == building_node)
        stmt = stmt.order_by(Reading.id.desc())
        return list(self.session.scalars(stmt).all())

    def list_all(self, building_node: str | None = None) -> list[Reading]:
        stmt = select(Reading)
        if building_node is not None:
            stmt = stmt.where(Reading.building_node == building_node)
        stmt = stmt.order_by(Reading.measured_at)
        return list(self.session.scalars(stmt).all())
