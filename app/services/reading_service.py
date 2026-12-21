# -*- coding: utf-8 -*-
"""Сервис приёма показаний (readings-service): проверка монотонности и правдоподобия (REQ-18, EC-5)."""

from app.models.reading import Reading
from app.repositories.reading_repository import ReadingRepository
from app.schemas.reading_schema import ReadingCreate


class ReadingService:
    def __init__(self, repo: ReadingRepository) -> None:
        self.repo = repo

    def ingest_reading(self, payload: ReadingCreate) -> Reading:
        """Принимает пакет от прибора учёта или эмулятора по единому тракту (REQ-19)."""
        reject_reason: str | None = None
        if payload.temperature_c < 0 or payload.temperature_c > 110:
            reject_reason = f"Неправдоподобная температура: {payload.temperature_c} °C"
        else:
            last = self.repo.get_last_accepted(payload.building_node)
            if last is not None and payload.measured_at <= last.measured_at:
                reject_reason = (
                    f"Время пакета ({payload.measured_at}) раньше или равно предыдущему "
                    f"принятому ({last.measured_at}) — EC-5"
                )

        reading = Reading(
            building_node=payload.building_node,
            measured_at=payload.measured_at,
            temperature_c=payload.temperature_c,
            source=payload.source,
            is_planned_outage=payload.is_planned_outage,
            work_order_ref=payload.work_order_ref,
            is_accepted=reject_reason is None,
            reject_reason=reject_reason,
        )
        return self.repo.create(reading)

    def list_readings(self, building_node: str | None = None) -> list[Reading]:
        return self.repo.list_all(building_node=building_node)

    def list_violations(self, building_node: str | None = None, threshold_c: float = 57.0) -> list[Reading]:
        return self.repo.list_violations(building_node=building_node, threshold_c=threshold_c)

    def list_rejected(self, building_node: str | None = None) -> list[Reading]:
        return self.repo.list_rejected(building_node=building_node)
