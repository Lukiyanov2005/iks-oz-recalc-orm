# -*- coding: utf-8 -*-
"""Расчёт снижения платы за ГВС по Приложению 1 к Правилам № 354 и согласование."""

from datetime import datetime

from app.models.audit_log import AuditLog
from app.models.reading import Reading
from app.models.recalculation import Recalculation
from app.repositories.appeal_repository import AppealRepository
from app.repositories.reading_repository import ReadingRepository
from app.repositories.recalculation_repository import RecalculationRepository
from app.schemas.recalculation_schema import (
    BillingSendResult,
    RecalculationAction,
    RecalculationCalcResponse,
    RecalculationCreate,
    RecalculationInterval,
)
from app.services.exceptions import ConflictError, NotFoundError, ValidationError

NORM_TEMP_C = 60.0
DAY_TOLERANCE_C = 3.0
NIGHT_TOLERANCE_C = 5.0


def _tolerance_for_hour(hour: int) -> float:
    return NIGHT_TOLERANCE_C if 0 <= hour < 5 else DAY_TOLERANCE_C


def _group_readings_to_intervals(
    readings: list[Reading],
    original_charge: float,
) -> tuple[list[RecalculationInterval], int, int, float]:
    """Группирует почасовые показания в смежные интервалы с одинаковой температурой/допуском."""
    intervals: list[RecalculationInterval] = []
    violation_hours = 0
    excluded_hours = 0
    total_pct = 0.0

    current: dict | None = None

    def flush(cur: dict) -> None:
        nonlocal violation_hours, excluded_hours, total_pct
        pct_total = round(cur["hours"] * cur["pct_per_hour"], 4)
        amt = round(original_charge * pct_total / 100.0, 2)
        if cur["excluded"]:
            excluded_hours += cur["hours"]
        elif cur["excess"] > 0:
            violation_hours += cur["hours"]
            total_pct += pct_total
        intervals.append(
            RecalculationInterval(
                interval=f"{cur['start']}–{cur['end']}",
                temperature_c=cur["temp"],
                norm_temp_c=NORM_TEMP_C,
                deviation_c=round(cur["dev"], 1),
                tolerance_c=cur["tol"],
                excess_c=round(cur["excess"], 1),
                hours=cur["hours"],
                percent_per_hour=round(cur["pct_per_hour"], 2),
                reduction_percent=round(pct_total, 2),
                reduction_amount=amt,
                excluded=cur["excluded"],
                basis=cur["basis"],
            )
        )

    for r in readings:
        dt = datetime.fromisoformat(r.measured_at)
        tol = _tolerance_for_hour(dt.hour)
        dev = max(0.0, NORM_TEMP_C - r.temperature_c)
        excess = max(0.0, dev - tol)
        excluded = r.is_planned_outage
        pct_h = 0.0 if (excluded or excess <= 0) else (int(excess // 3) * 0.1)
        basis = (
            (r.work_order_ref or "Плановое отключение (AC-3)")
            if excluded
            else ("В пределах допуска (AC-7)" if excess <= 0 else "Данные учёта")
        )
        sig = (r.temperature_c, tol, excluded, basis)
        end_str = (dt.replace(minute=0, second=0)).strftime("%d.%m.%Y %H:%M")
        next_hour = dt.hour + 1
        end_label = f"{next_hour:02d}:00" if next_hour < 24 else "24:00"
        if current is not None and current["sig"] == sig and current["prev_hour_end"] == dt.strftime("%Y-%m-%d %H:00"):
            current["hours"] += 1
            current["end"] = end_label
            current["prev_hour_end"] = (
                f"{dt.strftime('%Y-%m-%d')} 24:00"
                if next_hour == 24
                else f"{dt.strftime('%Y-%m-%d')} {next_hour:02d}:00"
            )
        else:
            if current is not None:
                flush(current)
            prev_end = (
                f"{dt.strftime('%Y-%m-%d')} 24:00"
                if next_hour == 24
                else f"{dt.strftime('%Y-%m-%d')} {next_hour:02d}:00"
            )
            current = {
                "sig": sig,
                "start": end_str,
                "end": end_label,
                "prev_hour_end": prev_end,
                "temp": r.temperature_c,
                "dev": dev,
                "tol": tol,
                "excess": excess,
                "hours": 1,
                "pct_per_hour": pct_h,
                "excluded": excluded,
                "basis": basis,
            }

    if current is not None:
        flush(current)

    return intervals, violation_hours, excluded_hours, round(total_pct, 2)


class RecalculationService:
    def __init__(
        self,
        recalc_repo: RecalculationRepository,
        appeal_repo: AppealRepository,
        reading_repo: ReadingRepository,
    ) -> None:
        self.recalc_repo = recalc_repo
        self.appeal_repo = appeal_repo
        self.reading_repo = reading_repo

    def calculate_preview(self, appeal_id: int) -> RecalculationCalcResponse:
        appeal = self.appeal_repo.get_by_id(appeal_id)
        if appeal is None:
            raise NotFoundError(f"Обращение id={appeal_id} не найдено")
        account = appeal.account
        readings = self.reading_repo.list_for_period(
            building_node=account.building_node,
            start_iso=appeal.period_start,
            end_iso=appeal.period_end,
            only_accepted=True,
        )
        if not readings:
            raise ValidationError("За указанный период нет принятых показаний (AC-2: введите данные по акту)")

        intervals, v_hours, ex_hours, pct = _group_readings_to_intervals(readings, account.monthly_charge)
        raw_amount = round(account.monthly_charge * pct / 100.0, 2)
        capped = raw_amount > account.monthly_charge
        reduction_amount = account.monthly_charge if capped else raw_amount
        final_charge = round(account.monthly_charge - reduction_amount, 2)
        confirmed = v_hours > 0 and pct > 0

        note = (
            "Нарушение подтверждено: расчёт выполнен по Приложению 1 к Правилам № 354."
            if confirmed
            else "Отклонение не превышает допустимого (3 °C днём / 5 °C ночью) — нарушение не подтверждено (AC-7)."
        )
        return RecalculationCalcResponse(
            appeal_id=appeal.id,
            appeal_number=appeal.appeal_number,
            billing_period=appeal.billing_period,
            original_charge=account.monthly_charge,
            total_hours=len(readings),
            violation_hours=v_hours,
            excluded_hours=ex_hours,
            reduction_percent=pct,
            reduction_amount=reduction_amount,
            final_charge=final_charge,
            is_violation_confirmed=confirmed,
            capped_by_charge=capped,
            intervals=intervals,
            note=note,
        )

    def create_recalculation(self, appeal_id: int, payload: RecalculationCreate) -> Recalculation:
        existing = self.recalc_repo.get_by_appeal_id(appeal_id)
        if existing is not None:
            raise ConflictError(f"Документ перерасчёта уже создан: {existing.doc_number}")
        preview = self.calculate_preview(appeal_id)
        status = "На согласовании" if preview.is_violation_confirmed else "Отказ"
        seq = len(self.recalc_repo.list_all()) + 312
        doc_number = f"ПР-{preview.billing_period}-{seq:04d}"
        recalc = self.recalc_repo.create(
            Recalculation(
                doc_number=doc_number,
                appeal_id=appeal_id,
                billing_period=preview.billing_period,
                norm_temp_c=NORM_TEMP_C,
                violation_hours=preview.violation_hours,
                excluded_hours=preview.excluded_hours,
                reduction_percent=preview.reduction_percent,
                reduction_amount=preview.reduction_amount,
                original_charge=preview.original_charge,
                final_charge=preview.final_charge,
                status=status,
                act_number=payload.act_number,
                comment=payload.comment or preview.note,
            )
        )
        self.recalc_repo.add_audit_log(
            AuditLog(
                recalculation_id=recalc.id,
                actor=payload.actor,
                action="Создан документ перерасчёта",
                reason=payload.act_number or preview.note,
                created_at=datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            )
        )
        return recalc

    def list_recalculations(self, status: str | None = None) -> list[Recalculation]:
        return self.recalc_repo.list_all(status=status)

    def get_recalculation(self, recalc_id: int) -> Recalculation:
        recalc = self.recalc_repo.get_by_id(recalc_id)
        if recalc is None:
            raise NotFoundError(f"Перерасчёт id={recalc_id} не найден")
        return recalc

    def approve_recalculation(self, recalc_id: int, payload: RecalculationAction) -> Recalculation:
        recalc = self.get_recalculation(recalc_id)
        if recalc.status not in {"Черновик", "На согласовании", "На доработке"}:
            raise ValidationError(f"Нельзя согласовать документ в статусе '{recalc.status}'")
        recalc.status = "Согласован"
        recalc.approved_by = payload.actor
        self.recalc_repo.update(recalc)
        self.recalc_repo.add_audit_log(
            AuditLog(
                recalculation_id=recalc.id,
                actor=payload.actor,
                action="Согласован перерасчёт (REQ-06)",
                reason=payload.reason or "Обоснование проверено",
                created_at=datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            )
        )
        return recalc

    def send_to_billing(self, recalc_id: int, actor: str = "Система интеграции") -> BillingSendResult:
        """Идемпотентная передача в биллинг (REQ-08)."""
        recalc = self.get_recalculation(recalc_id)
        if recalc.status == "Передан в биллинг" and recalc.billing_tx_id:
            return BillingSendResult(
                doc_number=recalc.doc_number,
                status=recalc.status,
                billing_tx_id=recalc.billing_tx_id,
                reduction_amount=recalc.reduction_amount,
                final_charge=recalc.final_charge,
                message="Повторная отправка: дубль не создан (идемпотентность по doc_number, REQ-08)",
            )
        if recalc.status != "Согласован":
            raise ValidationError("Передача в биллинг разрешена только после согласования специалистом (REQ-06)")
        tx_id = f"BILL-2026-{recalc.id:05d}"
        recalc.status = "Передан в биллинг"
        recalc.billing_tx_id = tx_id
        self.recalc_repo.update(recalc)
        self.appeal_repo.update_status(recalc.appeal_id, "Перерасчёт выполнен")
        self.recalc_repo.add_audit_log(
            AuditLog(
                recalculation_id=recalc.id,
                actor=actor,
                action="Передано в биллинг",
                reason=f"Транзакция {tx_id}",
                created_at=datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            )
        )
        return BillingSendResult(
            doc_number=recalc.doc_number,
            status=recalc.status,
            billing_tx_id=tx_id,
            reduction_amount=recalc.reduction_amount,
            final_charge=recalc.final_charge,
            message="Документ успешно принят биллингом; обращение переведено в статус «Перерасчёт выполнен»",
        )
