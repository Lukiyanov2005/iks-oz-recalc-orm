# -*- coding: utf-8 -*-
"""Демонстрационный сценарий ЛР №4 (ORM, Repository, миграции Alembic).

Воспроизводит сквозной пример из ЛР №3:
- Лицевой счёт 4401 2287 (г. Орехово-Зуево, ул. Мадонская, д. 14, кв. 57)
- Обращение ОБР-2026-04-1187 за апрель 2026 (ГВС, начисление 1 000,00 руб.)
- Почасовые показания за 12–13.04.2026 (15 ч, 1 ч планового отключения по наряду № 271)
- Черновик документа перерасчёта ПР-2026-04-0312 (14 ч нарушения, 3,8 %, 38,00 руб.)
"""

from datetime import datetime, timedelta

from app.db.database import SessionLocal
from app.models import Account, Appeal, AuditLog, Reading, Recalculation
from app.repositories import (
    AccountRepository,
    AppealRepository,
    ReadingRepository,
    RecalculationRepository,
)


def seed_and_demo() -> None:
    with SessionLocal() as session:
        acc_repo = AccountRepository(session)
        appeal_repo = AppealRepository(session)
        reading_repo = ReadingRepository(session)
        recalc_repo = RecalculationRepository(session)

        print("=== 1. Подключение к SQLite (iks_oz.db) и репозиториям ===")
        acc = acc_repo.get_by_number("4401 2287")
        if acc is None:
            acc = acc_repo.create(
                Account(
                    account_number="4401 2287",
                    owner_name="Иванов Сергей Петрович",
                    address="г. Орехово-Зуево, ул. Мадонская, д. 14, кв. 57",
                    building_node="МД-14-УЗЕЛ-1",
                    monthly_charge=1000.0,
                    volume_m3=4.0,
                    tariff_per_m3=250.0,
                )
            )
            print(f"Создан лицевой счёт: {acc.account_number} ({acc.address})")
        else:
            print(f"Найден существующий лицевой счёт: {acc.account_number}")

        appeal = appeal_repo.get_by_number("ОБР-2026-04-1187")
        if appeal is None:
            appeal = appeal_repo.create(
                Appeal(
                    appeal_number="ОБР-2026-04-1187",
                    account_id=acc.id,
                    service_type="ГВС",
                    billing_period="2026-04",
                    period_start="2026-04-12T18:00:00",
                    period_end="2026-04-13T09:00:00",
                    status="Зарегистрировано",
                    description="Снижение температуры горячей воды 12–13.04.2026",
                )
            )
            print(f"Создано обращение: {appeal.appeal_number} | статус: {appeal.status}")
        else:
            print(f"Найдено обращение: {appeal.appeal_number} | статус: {appeal.status}")

        print("\n=== 2. Загрузка почасовых показаний за 12–13.04.2026 ===")
        existing = reading_repo.list_for_period("МД-14-УЗЕЛ-1", "2026-04-12T18:00:00", "2026-04-13T09:00:00")
        if not existing:
            base = datetime(2026, 4, 12, 18, 0, 0)
            for h in range(15):
                ts = base + timedelta(hours=h)
                ts_iso = ts.strftime("%Y-%m-%dT%H:%M:%S")
                if ts.day == 13 and ts.hour == 4:
                    reading_repo.create(
                        Reading(
                            building_node="МД-14-УЗЕЛ-1",
                            measured_at=ts_iso,
                            temperature_c=49.0,
                            source="meter",
                            is_planned_outage=True,
                            work_order_ref="Наряд № 271",
                            is_accepted=True,
                        )
                    )
                else:
                    temp = 49.0 if (ts.day == 13 and 0 <= ts.hour < 4) else 48.0
                    reading_repo.create(
                        Reading(
                            building_node="МД-14-УЗЕЛ-1",
                            measured_at=ts_iso,
                            temperature_c=temp,
                            source="meter",
                            is_accepted=True,
                        )
                    )
            print("Сохранено 15 почасовых показаний (1 ч — плановое отключение, наряд № 271)")
        else:
            print(f"В БД уже имеется {len(existing)} показаний за период")

        violations = reading_repo.list_violations(building_node="МД-14-УЗЕЛ-1", threshold_c=57.0)
        print(f"Выборка нарушений (is_planned_outage=False, t < 57 °C): {len(violations)} ч")

        print("\n=== 3. Создание документа перерасчёта и запись в журнал ===")
        recalc = recalc_repo.get_by_doc_number("ПР-2026-04-0312")
        if recalc is None:
            recalc = recalc_repo.create(
                Recalculation(
                    doc_number="ПР-2026-04-0312",
                    appeal_id=appeal.id,
                    billing_period="2026-04",
                    norm_temp_c=60.0,
                    violation_hours=14,
                    excluded_hours=1,
                    reduction_percent=3.8,
                    reduction_amount=38.0,
                    original_charge=1000.0,
                    final_charge=962.0,
                    status="Черновик",
                    act_number="Акт № 1187-К",
                    comment="Расчёт по Правилам № 354, Приложение 1",
                )
            )
            recalc_repo.add_audit_log(
                AuditLog(
                    recalculation_id=recalc.id,
                    actor="Смирнова Е.В. (Диспетчер АДС)",
                    action="Сформирован черновик перерасчёта",
                    reason="Акт № 1187-К, наряд № 271",
                    created_at="2026-04-14T10:15:00",
                )
            )
        print(
            f"Документ {recalc.doc_number}: снижение {recalc.reduction_percent}% = "
            f"{recalc.reduction_amount:.2f} руб., к оплате {recalc.final_charge:.2f} руб."
        )

        print("\n=== 4. Проверка обновления статуса обращения ===")
        updated = appeal_repo.update_status(appeal.id, "На согласовании")
        print(f"Статус обращения {updated.appeal_number}: «Зарегистрировано» -> «{updated.status}»")

        found_by_acc = appeal_repo.get_by_account_number("4401 2287")
        print(f"Обращений по лицевому счёту 4401 2287 (JOIN): {len(found_by_acc)}")
        logs = recalc_repo.list_audit_logs(recalc.id)
        print(f"Записей в журнале действий по {recalc.doc_number}: {len(logs)}")


if __name__ == "__main__":
    seed_and_demo()
