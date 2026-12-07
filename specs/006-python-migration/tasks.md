# Tasks: Перенесення AgroFarm на Python

**Input**: Design documents from `/specs/006-python-migration/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Preserve the Java baseline and initialize the Python project.

- [ ] T001 Перемістити наявні каталоги `src/` і файл `pom.xml` у `legacy-java/` без змін їхнього вмісту у `legacy-java/`
- [ ] T002 Створити `pyproject.toml` із Python 3.14.2, FastAPI 0.165.2, Uvicorn 0.56.0, Pydantic 2.14.4, pytest 9.2.0 і HTTPX 0.29.0 для керування проєктом через `uv`
- [ ] T003 Створити структуру пакетів і тестів за планом у `src/agrofarm/` та `tests/`
- [ ] T004 Додати виключення каталогу `data/` у кореневий `.gitignore`
- [ ] T005 Побайтно скопіювати `legacy-java/src/main/resources/public/index.html`, `script.js` і `style.css` у `src/agrofarm/static/`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented.

**CRITICAL**: No user story work can begin until this phase is complete.

- [ ] T006 Реалізувати протокол `TechOperationStore` із методами `read`, `create`, `update` і `delete` у `src/agrofarm/domain/tech_operation_store.py`
- [ ] T007 Реалізувати незмінне представлення `OperationRecord` з обов'язковими непорожніми полями `operation_id`, `operation_type`, `status` і `field_id` у `src/agrofarm/domain/operation_record.py`
- [ ] T008 Реалізувати категоризований `OperationResult` без HTTP-коду з полями успіху, категорії відмови, українського повідомлення та успішних записів у `src/agrofarm/domain/operation_result.py`
- [ ] T009 Реалізувати сутність `TechOperation` із непорожніми `operation_id` і `operation_type`, початковим статусом `NOT_PLANNED` і одним власником поля у `src/agrofarm/domain/tech_operation.py`
- [ ] T010 Реалізувати `Field` із непорожніми `field_id` і `name`, початковими значеннями `F-01` і `Північне поле`, колекцією операцій і впровадженим `TechOperationStore` у `src/agrofarm/domain/field.py`
- [ ] T011 Реалізувати модуль ідентичності поля `F-01` / «Північне поле» у `src/agrofarm/config/field_identity_module.py`
- [ ] T012 Реалізувати зв'язування сховища та композиційного кореня у `src/agrofarm/persistence/database_module.py` і `src/agrofarm/demo_main.py`
- [ ] T013 Реалізувати базову абстракцію `AgrofarmWebServer` і її адаптацію до FastAPI в `src/agrofarm/infrastructure/agrofarm_web_server.py`
- [ ] T014 Реалізувати контролер, який передає запити до моделі й передає результати вигляду без SQL і HTTP-залежностей у `src/agrofarm/controller/agrofarm_controller.py`
- [ ] T015 Реалізувати вигляд `AgrofarmWebView`, вкладені `WebResponse` і `Message`, який перетворює `OperationResult` на HTTP-статус і JSON-дані у `src/agrofarm/view/agrofarm_web_view.py`

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel.

---

## Phase 3: User Story 1 - Керування технічними операціями у вебінтерфейсі (Priority: P1) 🎯 MVP

**Goal**: Запустити застосунок на порту 8080 і зберегти чотири CRUD-маршрути та статичну сторінку з поведінкою Java-версії.

**Independent Test**: Запустити Python-версію та перевірити `/`, три статичні ресурси й усі маршрути `/api/agrofarm` з успіхом і відповідними відмовами.

### Tests for User Story 1

- [ ] T016 [P] [US1] Додати успішні й відмовні HTTP-тести для `GET /api/agrofarm`, порожньої БД і `503` у `tests/infrastructure/test_javalin_agrofarm_web_server.py`
- [ ] T017 [P] [US1] Додати HTTP-тести для `POST /api/agrofarm`: успіх `201`, відмови `400`/`409`/`503` у `tests/infrastructure/test_javalin_agrofarm_web_server.py`
- [ ] T018 [P] [US1] Додати HTTP-тести для `PUT /api/agrofarm/{id}`: успіх `200`, відмови `400`/`404`/`409`/`503` і перевірку незмінності даних у `tests/infrastructure/test_javalin_agrofarm_web_server.py`
- [ ] T019 [P] [US1] Додати HTTP-тести для `DELETE /api/agrofarm/{id}`: успіх `200`, відмови `400`/`404`/`503` і перевірку незмінності даних у `tests/infrastructure/test_javalin_agrofarm_web_server.py`
- [ ] T020 [P] [US1] Додати тести видачі `/`, `/script.js` і `/style.css` та перевірки відсутнього ресурсу у `tests/infrastructure/test_javalin_agrofarm_web_server.py`

### Implementation for User Story 1

- [ ] T021 [P] [US1] Реалізувати клас `SQLiteTechOperationStore` із таблицею `tech_operations(operation_id PRIMARY KEY, operation_type, status, field_id)`, параметризованим CRUD і читанням за `operation_id` у `src/agrofarm/persistence/sqlite_tech_operation_store.py`
- [ ] T022 [P] [US1] Реалізувати створення каталогу `data/`, окремого тестового SQLite-файлу та першої порожньої БД у `src/agrofarm/persistence/database_module.py`
- [ ] T023 [US1] Реалізувати методи CRUD `Field.createOperation`, `updateOperation` і `deleteOperation` із відмовами для порожніх або чужих даних у `src/agrofarm/domain/field.py`
- [ ] T024 [US1] Реалізувати FastAPI-маршрути та вкладені `OperationRequest` і `ErrorMessage` у `src/agrofarm/infrastructure/javalin_agrofarm_web_server.py`
- [ ] T025 [US1] Додати StaticFiles для `src/agrofarm/static/` і оголосити маршрути `/api/agrofarm` до mount статичного каталогу у `src/agrofarm/infrastructure/javalin_agrofarm_web_server.py`
- [ ] T026 [US1] Зберегти зовнішні ключі `operationId`, `operationType`, `status`, `fieldId` і `message` та наявні українські повідомлення в `src/agrofarm/infrastructure/javalin_agrofarm_web_server.py` і `src/agrofarm/view/agrofarm_web_view.py`
- [ ] T027 [US1] Змінити `DemoMain` для створення/міграції БД, явного зв'язування залежностей і запуску сервера на порту 8080 у `src/agrofarm/demo_main.py`
- [ ] T028 [US1] Реалізувати міграцію `target/agrofarm.db` до `data/agrofarm.db` лише якщо destination відсутній і зберегти наявний destination без змін у `src/agrofarm/persistence/database_module.py`
- [ ] T029 [US1] Реалізувати ручну перевірку вебінтерфейсу для читацьких і CRUD-сценаріїв у `specs/006-python-migration/quickstart.md`

**Checkpoint**: User Story 1 should be fully functional and testable independently.

---

## Phase 4: User Story 2 - Збереження поведінки доменних класів (Priority: P1)

**Goal**: Перенести всі наявні доменні класи з незмінними правилами, станами, повідомленнями та межами.

**Independent Test**: Запустити окремі доменні тести, включно з тестом `Field` із fake `TechOperationStore` без SQLite.

### Tests for User Story 2

- [ ] T030 [P] [US2] Додати тести для спільних даних і вибору сезону `FarmParticipant` у `tests/domain/test_farm_participant.py`
- [ ] T031 [P] [US2] Додати тести плану культури й аналізу врожайності `Agronomist` у `tests/domain/test_agronomist.py`
- [ ] T032 [P] [US2] Додати тести планування й фіксації польової роботи з переданим `WeatherService` у `tests/domain/test_operator.py`
- [ ] T033 [P] [US2] Додати тести перевірки й обліку врожаю `Storekeeper` у `tests/domain/test_storekeeper.py`
- [ ] T034 [P] [US2] Додати тест `Field` із fake `TechOperationStore` без створення SQLite у `tests/domain/test_field.py`
- [ ] T035 [P] [US2] Додати тести незмінності стану для допуску й відмови `FieldWork.complete` у `tests/domain/test_field_work.py`
- [ ] T036 [P] [US2] Додати тести аналізу існуючих сезонних даних і відсутності нульової урожайності у `tests/domain/test_crop_yield_analysis.py`
- [ ] T037 [P] [US2] Додати тести необов'язкового модельованого прогнозу `WeatherService` у `tests/domain/test_weather_service.py`
- [ ] T038 [P] [US2] Додати тести контракту `IWorkPlan` у `tests/domain/test_work_plan.py`
- [ ] T039 [P] [US2] Додати окремі тести кожного обов'язкового поля `OperationRecord` у `tests/domain/test_operation_record.py`
- [ ] T040 [P] [US2] Додати тести успіху, категорії відмови й відсутності HTTP-коду в `OperationResult` у `tests/domain/test_operation_result.py`
- [ ] T041 [P] [US2] Додати тестові класи контролера й вигляду у `tests/controller/test_agrofarm_controller.py` і `tests/view/test_agrofarm_web_view.py`
- [ ] T070 [P] [US2] Додати тестові сценарії `TechOperation` для обов'язкових ID і типу, початкового статусу та незмінності стану після відмови у `tests/domain/test_tech_operation.py`
- [ ] T071 [P] [US2] Додати тестові сценарії `FieldIdentityModule` для порожніх ID і назви поля у `tests/config/test_field_identity_module.py`

### Implementation for User Story 2

- [ ] T042 [P] [US2] Перенести спільні дані учасника і вибір сезону у `src/agrofarm/domain/farm_participant.py`, клас `FarmParticipant`
- [ ] T043 [P] [US2] Перенести план культури й аналіз врожайності у `src/agrofarm/domain/agronomist.py` і `src/agrofarm/domain/crop_yield_analysis.py`
- [ ] T044 [P] [US2] Перенести планування польової роботи та передавання сервісу погоди у `src/agrofarm/domain/operator.py`
- [ ] T045 [P] [US2] Перенести перевірку й облік надходження врожаю у `src/agrofarm/domain/storekeeper.py`
- [ ] T046 [P] [US2] Перенести стани й повідомлення польової роботи у `src/agrofarm/domain/field_work.py`, класи `FieldWork` і `FieldWorkStatus`
- [ ] T047 [P] [US2] Перенести необов'язковий модельований прогноз без зовнішнього запиту у `src/agrofarm/domain/weather_service.py`
- [ ] T048 [P] [US2] Перенести контракт вибору сезону у `src/agrofarm/domain/i_work_plan.py`
- [ ] T049 [US2] Реалізувати в `Field.assignCropPlan` вимогу наявності сезону й культури і збереження попереднього плану після відмови у `src/agrofarm/domain/field.py`
- [ ] T050 [US2] Реалізувати в `Field.validateHarvest` вимогу до поля, непорожнього сезону, непорожнього ID квитанції, скінченного й додатного врожаю, унікального ID і незмінного стану після відмови у `src/agrofarm/domain/field.py`
- [ ] T051 [US2] Заборонити повтор того самої комбінації сезону й кількості врожаю незалежно від ID квитанції у `src/agrofarm/domain/field.py`
- [ ] T052 [US2] Реалізувати в `TechOperation.changeType` правило непорожнього типу і збереження попереднього типу після відмови у `src/agrofarm/domain/tech_operation.py`
- [ ] T053 [US2] Заборонити додавання до `Field` відсутньої операції або операції з іншим власником у `src/agrofarm/domain/field.py`
- [ ] T054 [US2] Реалізувати перевірку ID і збіг ID шляху з ID тіла тільки в контролері; вигляд лише перетворює `OperationResult` на HTTP-відповідь без предметних правил у `src/agrofarm/controller/agrofarm_controller.py` і `src/agrofarm/view/agrofarm_web_view.py`

**Checkpoint**: All User Stories 1 and 2 should be independently functional.

---

## Phase 5: User Story 3 - Відтворювана розробка та перевірка (Priority: P2)

**Goal**: Забезпечити установку через `uv`, запуск на порту 8080 і повний набір тестів однією командою без виробничої БД.

**Independent Test**: У чистому середовищі виконати команди README, запустити повний pytest без `data/agrofarm.db` і перевірити окремі тимчасові SQLite-файли.

### Tests for User Story 3

- [ ] T055 [P] [US3] Додати тести модуля БД і міграції з тимчасовим каталогом у `tests/persistence/test_database_module.py`
- [ ] T056 [P] [US3] Додати тести SQLite CRUD і сортування за `operation_id` із окремою тимчасовою БД-на-файл для кожного тесту у `tests/persistence/test_sqlite_tech_operation_store.py`
- [ ] T057 [P] [US3] Додати тест композиції `AgrofarmWebModule` і явного зв'язування у `tests/infrastructure/test_composition.py`
- [ ] T058 [P] [US3] Додати тест запуску `DemoMain` із підставною конфігурацією без реального порту або БД у `tests/test_demo_main.py`
- [ ] T059 [P] [US3] Додати тести незмінності статичних файлів щодо Java-оригіналів у `tests/infrastructure/test_javalin_agrofarm_web_server.py`
- [ ] T072 [P] [US3] Додати тестову перевірку абстракції `AgrofarmWebServer` із підставною конфігурацією без реального мережевого порту у `tests/infrastructure/test_agrofarm_web_server.py`

### Implementation for User Story 3

- [ ] T060 [US3] Реалізувати `AgrofarmWebModule` із явним зв'язуванням абстракції сервера з FastAPI-реалізацією у `src/agrofarm/infrastructure/agrofarm_web_module.py`
- [ ] T061 [US3] Додати кореневий lock-файл і конфігурацію запуску/тестів у `pyproject.toml` та `uv.lock`
- [ ] T062 [US3] Актуалізувати кореневий `README.md` розділами встановлення `uv`, запуску `uv run python -m agrofarm.demo_main`, тестів `uv run pytest` і адреси `http://localhost:8080/`
- [ ] T063 [US3] Додати короткий сценарій перевірки чистого середовища та ручних CRUD-перевірок у `specs/006-python-migration/quickstart.md`

**Checkpoint**: Full test suite should run from README commands without a preexisting production database.

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, consistency, and final validation across all stories.

- [ ] T064 Оновити текстові UML-діаграми фактичної Python-структури в `docs/class.mmd`, `docs/component.puml`, `docs/sequence.mmd` і `docs/state.mmd`
- [ ] T065 Записати CRC-картки таблицею «клас — обов'язки — співвиконавці» у `docs/crc.md`
- [ ] T066 Перевірити, що `docs/crc.xlsx` і `docs/usecase.puml` залишилися побайтно незмінними
- [ ] T067 Перевірити побайтову відповідність трьох статичних ресурсів у `src/agrofarm/static/` до Java-оригіналів у `legacy-java/src/main/resources/public/`
- [ ] T068 Запустити повний набір `uv run pytest` для `tests/` і усунути всі відмови в `pyproject.toml`
- [ ] T069 Запустити сервер через `uv run python -m agrofarm.demo_main`, перевірити порт 8080 і виконати ручну перевірку за `specs/006-python-migration/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately.
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories.
- **User Story 1 (Phase 3)**: Depends on Foundational completion.
- **User Story 2 (Phase 4)**: Depends on Foundational completion and can proceed independently of User Story 1.
- **User Story 3 (Phase 5)**: Depends on Setup and Foundational completion; validates the integrated project.
- **Polish (Phase N)**: Depends on all desired user stories being complete.

### User Story Dependencies

- **User Story 1 (P1)**: Independent after Foundational.
- **User Story 2 (P1)**: Independent after Foundational; shares domain entities with User Story 1 but must remain independently testable.
- **User Story 3 (P2)**: Uses both stories for full integration validation but is independently runnable through README commands.

### Within Each User Story

- Tests for a story are written and verified to fail before implementation.
- Protocols and entities precede controllers and web adapters.
- SQLite implementation precedes HTTP integration.
- Core implementation precedes integration and documentation.
- Story completes after its independent test criteria pass.

---

## Parallel Opportunities

- Setup tasks T003-T005 are parallelizable after T001-T002 establish the project baseline.
- Foundational protocol/entity tasks T006-T013 can be prepared in parallel; controller/view tasks T014-T015 follow shared contracts.
- In User Story 1, HTTP test tasks T016-T020 can run in parallel and implementation tasks T021-T022 can run in parallel.
- In User Story 2, tests T030-T041 and class implementations T042-T048 can run in parallel within separate files.
- In User Story 3, test tasks T055-T059 can run in parallel.
- Different user stories can proceed in parallel after Phase 2 once team capacity allows.

---

## Parallel Example: User Story 1

```bash
# Launch User Story 1 HTTP tests together:
Task: "GET /api/agrofarm success, empty database and 503 in tests/infrastructure/test_javalin_agrofarm_web_server.py"
Task: "POST /api/agrofarm success and error statuses in tests/infrastructure/test_javalin_agrofarm_web_server.py"
Task: "PUT /api/agrofarm/{id} success and error statuses in tests/infrastructure/test_javalin_agrofarm_web_server.py"
Task: "DELETE /api/agrofarm/{id} success and error statuses in tests/infrastructure/test_javalin_agrofarm_web_server.py"

# Launch independent persistence implementation:
Task: "Implement SQLiteTechOperationStore in src/agrofarm/persistence/sqlite_tech_operation_store.py"
Task: "Implement DatabaseModule and temporary database setup in src/agrofarm/persistence/database_module.py"
```

---

## Parallel Example: User Story 2

```bash
# Launch independent domain test files:
Task: "tests/domain/test_farm_participant.py"
Task: "tests/domain/test_agronomist.py"
Task: "tests/domain/test_operator.py"
Task: "tests/domain/test_storekeeper.py"
Task: "tests/domain/test_field_work.py"

# Launch independent domain implementations:
Task: "src/agrofarm/domain/farm_participant.py"
Task: "src/agrofarm/domain/agronomist.py"
Task: "src/agrofarm/domain/operator.py"
Task: "src/agrofarm/domain/storekeeper.py"
Task: "src/agrofarm/domain/weather_service.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup.
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories).
3. Complete Phase 3: User Story 1.
4. Stop and validate User Story 1 independently through HTTP and static-resource tests.
5. Deploy/demo only if ready.

### Incremental Delivery

1. Complete Setup and Foundational - Foundation ready.
2. Add User Story 1 - Test independently - Deploy/Demo (MVP).
3. Add User Story 2 - Run domain tests independently - Verify no domain regression.
4. Add User Story 3 - Run complete clean-environment validation.
5. Complete Polish - Validate documentation and byte-for-byte static resources.

### Parallel Team Strategy

1. Team completes Setup and Foundational together.
2. Once Foundational is complete:
   - Developer A: User Story 1.
   - Developer B: User Story 2.
   - Developer C: User Story 3 test infrastructure.
3. The team completes Polish and final validation together.

---

## Notes

- [P] tasks = different files, no dependencies.
- [Story] label maps a task to its user story for traceability.
- Each user story is independently completable and testable.
- SQLite tests must use separate temporary database files and remove them after completion.
- Java source and static resources remain immutable in `legacy-java/`.
- Commit after each task or logical group.
