# iks-oz-recalc-orm

Информационная система мониторинга качества коммунальных ресурсов (ГВС) и автоматизированного перерасчёта платы для **ООО «ИКС Орехово-Зуево»**.

Учебный проект по дисциплине «Командное проектирование и разработка» (ВлГУ, кафедра ВТиСУ, гр. ПИ-123, **Лукиянов А.И.**, преподаватель Ряузов С.А., 2026).

## Стек технологий
- **Python 3.12**
- **SQLAlchemy 2.0** (типизированные декларативные модели `Mapped` / `mapped_column`)
- **Alembic** (миграции БД, начальная ревизия `dd2d79ca60cc`)
- **SQLite** (`iks_oz.db`) — локальный учебный стенд (целевая СУБД ВКР — **PostgreSQL 16**)
- **FastAPI + Pydantic v2 + Uvicorn** (REST API и слой бизнес-логики, ЛР №5)

## Структура проекта
- `app/db/` — движок SQLAlchemy, `Base`, фабрика сессий `SessionLocal`
- `app/models/` — ORM-модели (`Account`, `Appeal`, `Reading`, `Recalculation`, `AuditLog`)
- `app/repositories/` — паттерн Repository (CRUD, `selectinload`, выборки нарушений и отклонённых пакетов)
- `app/schemas/` — Pydantic v2 схемы запросов и ответов
- `app/services/` — бизнес-логика (расчёт по Правилам № 354, приём показаний EC-5, согласование и биллинг REQ-06/REQ-08)
- `app/controllers/` — FastAPI роутеры `/accounts`, `/appeals`, `/readings`, `/recalculations`
- `app/dependencies.py`, `app/main.py` — DI-зависимости и точка входа приложения
- `alembic/` — конфигурация и ревизии миграций БД
- `iks_oz_api_postman_collection.json` — коллекция запросов Postman

## Запуск
```bash
alembic upgrade head
python main.py
uvicorn app.main:app --reload
```
Интерактивная документация OpenAPI / Swagger UI доступна по адресу `http://127.0.0.1:8000/docs`.
