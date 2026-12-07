# Implementation Plan: Перенесення AgroFarm на Python

**Branch**: `006-python-migration` | **Date**: 2026-12-07 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/006-python-migration/spec.md`

## Summary

Перенести наявний Java-застосунок AgroFarm у Python-проєкт зі збереженням доменної поведінки, MVC-меж, HTTP-контракту та статичних сторінок. Реалізація використовуватиме FastAPI, `sqlite3`, явне впровадження залежностей через конструктор/композиційний корінь, `uv` і `pytest`.

Java-код розміщується в `legacy-java/` і надалі не змінюється. Новий код організовано за доменом, контролером, виглядом, інфраструктурою та збереженням; статичні файли розміщуються в `src/agrofarm/static/`, що є каталогом, прийнятним для FastAPI `StaticFiles`.

## Technical Context

**Language/Version**: Python 3.14.2

**Primary Dependencies**: FastAPI 0.165.2, Uvicorn 0.56.0, Pydantic 2.14.4

**Storage**: стандартний `sqlite3`; виробничий файл `data/agrofarm.db`

**Testing**: pytest 9.2.0, HTTPX 0.29.0

**Target Platform**: локальний Linux-сервер, порт `8080`

**Project Type**: однопроєктний вебзастосунок MVC з JSON HTTP API

**Performance Goals**: навчальний локальний застосунок; окремих вимог пропускної здатності немає

**Constraints**: тільки наявні сутності/маршрути/правила; без консольних сценаріїв CRUD; без додаткових доменних функцій

**Scale/Scope**: перенесення наявних класів, чотирьох CRUD-маршрутів, SQLite-сховища та однієї статичної сторінки

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- Мінімальна складність: не додавати DI-фреймворк або нові абстракції поза потребою.
- Єдина відповідальність: окремо домен, контролер, вигляд, FastAPI-адаптер і SQLite-сервіс.
- MVC: домен не залежить від FastAPI/HTTP/SQLite; контролер не містить SQL; вигляд не містить предметних правил.
- FastAPI: залежність від вебфреймворку зосереджена в одному адаптері; сервер запускається локально на порту `8080`.
- Інверсія залежностей: протоколи Python та явне впровадження в композиційному корені.
- Мова: ідентифікатори англійською, пояснення українською.
- Документація: UML у `docs/`, зміни українською.
- SQL: лише у класах-сервісах Python.
- Інструменти: `uv`, `pytest`, стандартний `sqlite3`.

Після проєктування gate повторно пройдено: усі артефакти зберігають межі MVC, не вводять нових сутностей або маршрутів, не змінюють контракт або статичні ресурси та розміщують FastAPI-залежність в одному адаптері.

## Project Structure

### Documentation (this feature)

```text
specs/006-python-migration/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── http-api.md
└── spec.md
```

### Source Code (repository root)

```text
legacy-java/
├── src/
└── pom.xml

src/agrofarm/
├── demo_main.py
├── domain/
│   ├── agronomist.py
│   ├── crop_yield_analysis.py
│   ├── farm_participant.py
│   ├── field.py
│   ├── field_work.py
│   ├── i_work_plan.py
│   ├── operation_record.py
│   ├── operation_result.py
│   ├── operator.py
│   ├── storekeeper.py
│   ├── tech_operation.py
│   ├── tech_operation_store.py
│   └── weather_service.py
├── controller/agrofarm_controller.py
├── view/agrofarm_web_view.py
├── infrastructure/
│   ├── agrofarm_web_server.py
│   ├── agrofarm_web_module.py
│   └── javalin_agrofarm_web_server.py
├── persistence/
│   ├── database_module.py
│   └── sqlite_tech_operation_store.py
├── config/field_identity_module.py
└── static/
    ├── index.html
    ├── script.js
    └── style.css

tests/
├── config/
├── controller/
├── domain/
├── infrastructure/
├── persistence/
├── view/
└── test_demo_main.py

data/                         # виключено з git; файл agrofarm.db
docs/
└── crc.md
```

**Structure Decision**: Обрано один вебпроєкт із папками за відповідальностями, як у нотації Java. Використано явне впровадження замість dependency-injector. StaticFiles у каталозі `src/agrofarm/static/` приймає FastAPI.

## Complexity Tracking

Порушень конституції для обґрунтування немає.
