# Feature Specification: Перенесення AgroFarm на Python

**Feature Branch**: `individual` (робота в Git виконується в поточній гілці без створення нової гілки)

**Created**: 2026-12-07

**Status**: Draft

**Input**: Перенести AgroFarm з Java на Python зі збереженням поведінки коду після останньої виконаної задачі `005` (`specs/005-agrofarm-mvc-web`), документувати відповідність реалізації та перевірок і дотриматися обмежень Конституції.

## Clarifications

### Session 2026-12-07

- Q: Як має оброблятися одночасна наявність `target/agrofarm.db` і `data/agrofarm.db` під час міграції? → A: Зберегти `data/agrofarm.db`, проігнорувати `target/agrofarm.db`.
- Q: Як нова версія підтвердить поведінкову відповідність legacy Java? → A: Лише Python-тести за таблицею відповідності поведінки.
- Q: Як тестовий набір повинен ізолювати перевірки SQLite? → A: Тимчасова БД на файл для кожного тесту.

## Межі та джерела поведінки

Ця специфікація визначає лише перенесення та потрібні для нього зміни. Вимоги попередніх задач повторно не визначаються: базові сценарії предметної області описані в `specs/001-agrofarm-uml-diagrams/spec.md` і `specs/002-agrofarm-prototype/spec.md`; збереження даних — у `specs/004-sqlite-guice-storage/spec.md`; поточний MVC-вебінтерфейс і API — у `specs/005-agrofarm-mvc-web/spec.md`, `specs/005-agrofarm-mvc-web/contracts/http-api.md` та `specs/005-agrofarm-mvc-web/data-model.md`. Архітектурний і користувацький контекст також містять `docs/class.mmd`, `docs/component.puml`, `docs/sequence.mmd`, `docs/state.mmd`, `docs/usecase.puml`, `docs/crc.xlsx` і кореневий `README.md`.

Найвищий наявний номер виконаної задачі — **005**. Якщо в перелічених документах є розбіжність, еталоном є незмінений Java-код, який після перенесення зберігатиметься в `legacy-java/`.

### Виявлені розбіжності, які треба врахувати

- Код `DemoMain` після задачі 005 запускає вебсервер на порту 8080 і друкує лише адресу запуску. Консольні сезонні сценарії зі специфікації 002 не запускаються, хоча відповідні доменні класи та їхні методи залишилися в `src`; переносити автоматичний запуск тих сценаріїв не можна.
- `docs/class.mmd` описує актуальний MVC-шлях, але не показує всі доменні класи, що збереглися у Java-коді. `docs/state.mmd` і `docs/usecase.puml` описують сезонні доменні сценарії. Під час оновлення змінюються лише файли діаграм, які дозволено змінювати; `docs/usecase.puml` і `docs/crc.xlsx` залишаються незмінними.
- Поточне читання повертає всі записи SQLite, відсортовані за `operation_id`; кеш `Field` при цьому містить лише записи свого поля. Зміна й видалення дозволені лише для записів поля-власника. Цю поведінку має визначати код, а не узагальнений опис одного початкового поля.
- `Field.recordHarvest(..., sourceNote)` приймає додаткову примітку, але код її не зберігає й не використовує. Перенесення не має додавати таке збереження.

## User Scenarios & Testing *(mandatory)*

### User Story 1 — Керування технічними операціями у вебінтерфейсі (Priority: P1)

Користувач запускає AgroFarm, відкриває локальну сторінку й переглядає, додає, змінює або видаляє технічні операції згідно з наявною поведінкою.

**Why this priority**: це основний сценарій після задачі 005; він є еталоном функціональної сумісності перенесення.

**Independent Test**: запустити Python-версію, перевірити сторінку й кожен наявний API-маршрут, включно з успішним запитом та відмовою з відповідним кодом стану.

**Acceptance Scenarios**:

1. **Given** сервер не запущений і застосунок запускають, **When** він стартує, **Then** він слухає порт 8080, обслуговує незмінені статичні файли та надає той самий API.
2. **Given** сховище має записи або є порожнім, **When** користувач читає список, **Then** відповідь і сторінка показують відповідно збережені записи або наявний порожній стан.
3. **Given** користувач надсилає коректну зміну, **When** сервер її приймає, **Then** результат, повідомлення, код відповіді та повторне читання відповідають поведінці Java-коду.
4. **Given** запит порушує наявне правило або сховище недоступне, **When** сервер обробляє запит, **Then** він повертає наявне українське повідомлення й статус помилки, а відхилена зміна не змінює дані.

### User Story 2 — Збереження поведінки доменних класів (Priority: P1)

Розробник використовує перенесені доменні класи для тих самих планів, операцій поля, польових робіт, обліку врожаю й аналізу, що й у Java-коді.

**Why this priority**: поведінка всіх наявних класів є базою для вебзастосунку й частиною вимоги функціональної сумісності.

**Independent Test**: окремі автоматизовані тести перевіряють сценарії та правила кожного класу; усі відмови перевіряють незмінність стану.

**Acceptance Scenarios**:

1. **Given** коректні доменні дані, **When** викликають відповідну наявну операцію, **Then** результат, стан і повідомлення відповідають Java-коду.
2. **Given** дані не проходять наявну перевірку, **When** операція відхиляється, **Then** попередній стан залишається незмінним.
3. **Given** немає модельованого прогнозу або даних урожаю, **When** виконують відповідну операцію, **Then** результат відповідає наявному коду й не вигадує зовнішні дані чи нульову врожайність.

### User Story 3 — Відтворювана розробка та перевірка (Priority: P2)

Розробник встановлює залежності, запускає застосунок і всі автоматизовані тести командами, описаними в README.

**Why this priority**: однокомандна перевірка без попередньої бази даних робить перенесення відтворюваним і дозволяє перевірити модель незалежно від SQLite.

**Independent Test**: у чистому середовищі виконати команди README; окремо перевірити тести з відсутнім файлом БД та класом-цілим, що отримує підставну реалізацію сервісного інтерфейсу.

**Acceptance Scenarios**:

1. **Given** залежності встановлені, **When** розробник виконує єдину команду тестів, **Then** повний набір автоматизованих тестів запускається й не вимагає наявної бази даних.
2. **Given** тестує модель, **When** вона отримує підставне сховище через інтерфейс, **Then** правила перевіряються без створення чи відкриття SQLite-файлу.

### Edge Cases

- Під час першого запуску бази даних немає; застосунок створює її в `data/`, а список операцій порожній.
- У репозиторії вже є `target/agrofarm.db`; дані та схема переносяться до `data/agrofarm.db`, лише якщо destination ще не існує. Якщо `data/agrofarm.db` уже існує, він зберігається без змін, а файл-оригінал `target/agrofarm.db` ігнорується.
- Запит містить невалідний JSON, порожнє значення, повторний ID, ID у тілі PUT, що не збігається з ID шляху, або ID відсутньої чи чужої операції.
- SQLite не читається або не приймає зміну; відмова не маскується як успішна порожня відповідь.
- Значення містить HTML-спеціальні символи; незмінений клієнтський сценарій показує його як текст.
- Залежність SQLite відсутня в тесті моделі; підставна реалізація інтерфейсу забезпечує тестування без БД.
- Під час портативного перенесення не змінюються українські повідомлення, назви класів, зовнішні JSON-ключі й поведінка статичних ресурсів.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Нова версія MUST зберігати поведінку Java-коду після задачі 005 та не переписувати вимоги попередніх задач; джерела цих вимог перелічені в розділі «Межі та джерела поведінки».
- **FR-002**: Перед перенесенням MUST помістити наявні `src/` і `pom.xml` у `legacy-java/`, не змінюючи їхнього вмісту. Після цього вміст `legacy-java/` MUST NOT змінюватися.
- **FR-003**: Назви наявних класів MUST зберігатися. Назви методів, атрибутів і файлів у новій версії MUST відповідати конвенціям Python; зовнішні JSON-ключі й усі наявні повідомлення українською MUST зберігатися без змін.
- **FR-004**: Перенесення MUST зберігати наявний набір класів, відповідальності, композицію `Field`—`TechOperation`, контракти інтерфейсів, правила домену та поточні межі MVC. Нові доменні класи, таблиці БД, API-маршрути, сценарії та правила перевірки MUST NOT додаватися.
- **FR-005**: Заміни Java-засобів MUST відповідати `.specify/memory/constitution.md` і бути перелічені в таблиці відповідності нижче. Проєкт MUST використовувати `uv` для залежностей і запуску та `pytest` для тестів; вебсервер MUST використовувати FastAPI на порту `8080`; збереження MUST використовувати стандартний `sqlite3`. Для DI достатньо явного передавання залежностей і зв'язування в точці композиції; `dependency-injector` додається лише за доведеної потреби.
- **FR-006**: Файл SQLite MUST розташовуватися в `data/agrofarm.db`; каталог `data/` MUST бути виключений у `.gitignore`. Під час перенесення наявного `target/agrofarm.db` його файл зі збереженою схемою й записами переноситься до `data/agrofarm.db` без зміни даних, якщо destination ще не існує; якщо destination існує, він зберігається без змін і `target/agrofarm.db` ігнорується. Коли жодного файла БД немає, застосунок створює нову порожню БД.
- **FR-007**: API MUST зберігати контракт `specs/005-agrofarm-mvc-web/contracts/http-api.md`: ті самі чотири маршрути CRUD, JSON-форми, українські повідомлення, коди успіху й відмови, включно з `503` при недоступному сховищі. Вебсервер MUST слухати порт `8080`.
- **FR-008**: Три статичні ресурси `index.html`, `script.js` і `style.css` MUST бути перенесені з Java-ресурсів байт у байт. У разі розходження між відповіддю сервера та статичною сторінкою виправляється сервер, а не клієнтські файли.
- **FR-009**: Автоматизовані тести MUST запускатися однією командою з README та MUST NOT залежати від існування виробничого або попереднього файла БД. Перевірки SQLite MUST використовувати окрему тимчасову БД-на-файл для кожного тесту й видаляти її після завершення. Для кожного наявного правила валідації MUST існувати тест, який підтверджує відмову та відсутність змін стану. Для кожного API-маршруту MUST бути тест успіху й тест відмови з перевіркою HTTP-статусу.
- **FR-010**: Тести MUST перевіряти клас-ціле `Field` з підставною реалізацією `TechOperationStore`, переданою через інтерфейс; такий тест MUST працювати без SQLite.
- **FR-011**: Після задачі 005 окремих консольних сценаріїв запуску немає: `DemoMain` піднімає сервер і друкує повідомлення про його адресу. Перенесення MUST не повертати видалені сценарії; якщо з'являться консольні сценарії в базовій Java-версії, кожен із них перевіряється автоматизованим тестом підготовленого введення та повідомлення.
- **FR-012**: Специфікація MUST містити таблицю відповідності «поведінка в Java-версії — де реалізовано в новому коді — чим перевіряється», з окремим рядком для кожного класу, маршруту та правила валідації, перелічених нижче. У кожному рядку MUST бути посилання на опис поведінки в `specs/` або `docs/`. Поведінкова відповідність перевіряється виключно автоматизованими Python-тестами за цими рядками та без окремого диференційного запуску Java/Python.
- **FR-013**: Кореневий `README.md` MUST зберегти наявні змістові розділи, актуалізувати їх за новою реалізацією та замінити Java-команди командами встановлення залежностей, запуску й тестів.
- **FR-014**: Діаграми в `docs/`, які відповідають фактично перенесеній структурі й поведінці, MUST бути актуалізовані зі збереженням наявної нотації. CRC-картки MUST бути записані таблицею «клас — обов'язки — співвиконавці» у `docs/crc.md`. Файли `docs/crc.xlsx` і `docs/usecase.puml` MUST NOT змінюватися.

### Таблиця відповідності поведінки

Шляхи `src/agrofarm/` і `tests/` у стовпці реалізації визначаються структурою Python-проєкту; перевірки мають бути автоматизованими, якщо не зазначено ручну перевірку.

#### Класи

| Поведінка в Java-версії — опис | Де реалізовано в новому коді | Чим перевіряється |
|---|---|---|
| `FarmParticipant`: спільні дані учасника та вибір сезону (`specs/002-agrofarm-prototype/data-model.md`) | `src/agrofarm/domain/farm_participant.py`, клас `FarmParticipant` | `tests/domain/test_farm_participant.py` |
| `Agronomist`: план культури та аналіз урожайності (`specs/002-agrofarm-prototype/spec.md`, історія 1) | `src/agrofarm/domain/agronomist.py`, клас `Agronomist` | `tests/domain/test_agronomist.py` |
| `Operator`: планування й фіксація польової роботи з переданим сервісом погоди (`specs/002-agrofarm-prototype/data-model.md`) | `src/agrofarm/domain/operator.py`, клас `Operator` | `tests/domain/test_operator.py` |
| `Storekeeper`: перевірка й облік надходження врожаю (`specs/002-agrofarm-prototype/data-model.md`) | `src/agrofarm/domain/storekeeper.py`, клас `Storekeeper` | `tests/domain/test_storekeeper.py` |
| `Field`: композиція операцій, плани культур, урожай і CRUD через сервіс (`specs/005-agrofarm-mvc-web/data-model.md`) | `src/agrofarm/domain/field.py`, клас `Field` | `tests/domain/test_field.py`; fake `TechOperationStore` без SQLite |
| `FieldWork` і `FieldWorkStatus`: стан роботи, перевірки перед завершенням і повідомлення (`docs/state.mmd`, `specs/002-agrofarm-prototype/spec.md`) | `src/agrofarm/domain/field_work.py`, класи `FieldWork` і `FieldWorkStatus` | `tests/domain/test_field_work.py` |
| `CropYieldAnalysis`: сезонне порівняння лише наявних даних (`specs/002-agrofarm-prototype/data-model.md`) | `src/agrofarm/domain/crop_yield_analysis.py`, клас `CropYieldAnalysis` | `tests/domain/test_crop_yield_analysis.py` |
| `WeatherService`: необов'язковий модельований прогноз без зовнішнього запиту (`specs/002-agrofarm-prototype/data-model.md`) | `src/agrofarm/domain/weather_service.py`, клас `WeatherService` | `tests/domain/test_weather_service.py` |
| `TechOperation`: тип, ID, стан, належність одному полю та повідомлення про планування (`specs/005-agrofarm-mvc-web/data-model.md`, `docs/state.mmd`) | `src/agrofarm/domain/tech_operation.py`, клас `TechOperation` | `tests/domain/test_tech_operation.py` |
| `IWorkPlan`: спільний контракт вибору сезону (`specs/002-agrofarm-prototype/data-model.md`) | `src/agrofarm/domain/i_work_plan.py`, клас `IWorkPlan` | `tests/domain/test_work_plan.py` |
| `TechOperationStore`: контракт збереження, читання, додавання, зміни й видалення (`specs/004-sqlite-guice-storage/spec.md`) | `src/agrofarm/domain/tech_operation_store.py`, клас/інтерфейс `TechOperationStore` | `tests/domain/test_field.py` із підставною реалізацією |
| `OperationRecord`: незмінний запис із чотирма обов'язковими значеннями (`specs/005-agrofarm-mvc-web/data-model.md`) | `src/agrofarm/domain/operation_record.py`, клас `OperationRecord` | `tests/domain/test_operation_record.py` |
| `OperationResult`: успіх, категорія відмови, повідомлення й записи без HTTP-коду (`specs/005-agrofarm-mvc-web/data-model.md`) | `src/agrofarm/domain/operation_result.py`, клас `OperationResult` | `tests/domain/test_operation_result.py` |
| `AgrofarmController`: передача запитів до `Field` і результатів до вигляду без SQL/HTTP-залежності (`specs/005-agrofarm-mvc-web/spec.md`, FR-012) | `src/agrofarm/controller/agrofarm_controller.py`, клас `AgrofarmController` | `tests/controller/test_agrofarm_controller.py` |
| `AgrofarmWebView`, вкладені `WebResponse` і `Message`: перетворення результатів на коди й тіло відповіді (`specs/005-agrofarm-mvc-web/spec.md`, FR-013) | `src/agrofarm/view/agrofarm_web_view.py`, ті самі назви класів | `tests/view/test_agrofarm_web_view.py` |
| `AgrofarmWebServer`: абстракція запуску й зупинки сервера (`specs/005-agrofarm-mvc-web/spec.md`, FR-014; `docs/class.mmd`) | `src/agrofarm/infrastructure/agrofarm_web_server.py`, клас `AgrofarmWebServer` | `tests/infrastructure/test_agrofarm_web_server.py` |
| `JavalinAgrofarmWebServer`, вкладені `OperationRequest` і `ErrorMessage`: маршрути, JSON і статичні ресурси (`specs/005-agrofarm-mvc-web/contracts/http-api.md`) | `src/agrofarm/infrastructure/javalin_agrofarm_web_server.py`, ті самі назви класів; реалізація на FastAPI | `tests/infrastructure/test_javalin_agrofarm_web_server.py` |
| `SQLiteTechOperationStore`: схема `tech_operations`, сортування читання, параметризований CRUD і конфлікт ID (`specs/005-agrofarm-mvc-web/data-model.md`) | `src/agrofarm/persistence/sqlite_tech_operation_store.py`, клас `SQLiteTechOperationStore` | `tests/persistence/test_sqlite_tech_operation_store.py` |
| `DatabaseModule`: з'єднання зі сховищем і шлях файлу БД (`specs/004-sqlite-guice-storage/spec.md`, FR-004) | `src/agrofarm/persistence/database_module.py`, клас `DatabaseModule`; шлях `data/agrofarm.db` | `tests/persistence/test_database_module.py` |
| `FieldIdentityModule`: конфігурація `F-01` / «Північне поле» (`specs/005-agrofarm-mvc-web/data-model.md`) | `src/agrofarm/config/field_identity_module.py`, клас `FieldIdentityModule` | `tests/config/test_field_identity_module.py` |
| `AgrofarmWebModule`: зв'язування абстракції сервера з реалізацією (`specs/005-agrofarm-mvc-web/spec.md`, FR-020) | `src/agrofarm/infrastructure/agrofarm_web_module.py`, клас `AgrofarmWebModule`; зв'язування в композиційному корені | `tests/infrastructure/test_composition.py` |
| `DemoMain`: створення каталогу БД, композиція застосунку й запуск на 8080 без сезонних сценаріїв (`specs/005-agrofarm-mvc-web/spec.md`, FR-021; `README.md`) | `src/agrofarm/demo_main.py`, клас `DemoMain` | `tests/test_demo_main.py`; ручний запуск за README |

#### Маршрути та запуск

| Поведінка в Java-версії — опис | Де реалізовано в новому коді | Чим перевіряється |
|---|---|---|
| `GET /api/agrofarm`: усі записи за `operation_id`; порожня база — `[]`; помилка сховища — `503` (`specs/005-agrofarm-mvc-web/contracts/http-api.md`) | Маршрут у `JavalinAgrofarmWebServer` | Успішний запит, порожня відповідь і відмова `503` у `tests/infrastructure/test_javalin_agrofarm_web_server.py` |
| `POST /api/agrofarm`: додає унікальні непорожні дані; успіх `201`, помилки `400`/`409`/`503` (`specs/005-agrofarm-mvc-web/contracts/http-api.md`) | Той самий наявний маршрут | Успішний запит і кожен тип відмови з перевіркою статусу |
| `PUT /api/agrofarm/{id}`: змінює лише тип; ID тіла збігається з ID шляху; статуси `200`/`400`/`404`/`409`/`503` (`specs/005-agrofarm-mvc-web/contracts/http-api.md`) | Той самий наявний маршрут | Успіх і відмови з перевіркою статусу та незмінності даних |
| `DELETE /api/agrofarm/{id}`: видаляє лише наявну операцію поля-власника; статуси `200`/`400`/`404`/`503` (`specs/005-agrofarm-mvc-web/contracts/http-api.md`) | Той самий наявний маршрут | Успіх і відмови з перевіркою статусу та стану |
| `GET /`, `/script.js`, `/style.css`: сторінка й незмінені статичні файли (`specs/005-agrofarm-mvc-web/contracts/http-api.md`) | Статичні ресурси з `src/main/resources/public/`, перенесені без змін і віддані FastAPI-адаптером | Перевірка незмінності файлів і HTTP-видачі; відсутній ресурс повертає відмову |
| Запуск `DemoMain`: вебсервер доступний на 8080; автоматичного консольного сезонного сценарію немає (`specs/005-agrofarm-mvc-web/spec.md`, FR-021) | `src/agrofarm/demo_main.py` | Тест запуску з підставною конфігурацією та ручна перевірка адреси |

#### Правила перевірки даних і відмови

| Поведінка в Java-версії — опис | Де реалізовано в новому коді | Чим перевіряється |
|---|---|---|
| ID та назва `Field` не можуть бути порожніми (`src/main/java/agrofarm/Field.java`) | Конструктор `Field` у `src/agrofarm/domain/field.py` | `tests/domain/test_field.py`: відмова, об'єкт не створюється |
| ID та назва поля в `FieldIdentityModule` не можуть бути порожніми (`src/main/java/agrofarm/config/FieldIdentityModule.java`) | `FieldIdentityModule` у `src/agrofarm/config/field_identity_module.py` | `tests/config/test_field_identity_module.py` |
| План культури вимагає сезону й культури; відмова не змінює план (`src/main/java/agrofarm/Field.java`) | `Field.assignCropPlan` | `tests/domain/test_field.py`: попередній план незмінний |
| `Field.addOperation` відхиляє відсутню операцію; операція не може перейти від іншого власника (`src/main/java/agrofarm/Field.java`, `TechOperation.java`) | `Field` і `TechOperation` | `tests/domain/test_field.py`, `tests/domain/test_tech_operation.py`: власник і колекція незмінні |
| ID `TechOperation` обов'язковий (`src/main/java/agrofarm/TechOperation.java`) | Конструктор `TechOperation` | `tests/domain/test_tech_operation.py` |
| Тип `TechOperation` обов'язковий під час створення та зміни (`src/main/java/agrofarm/TechOperation.java`) | Конструктор і `changeType` | `tests/domain/test_tech_operation.py`: тип лишається незмінним після відмови |
| Кожне з полів `OperationRecord` — ID, тип, стан і ID поля — обов'язкове (`src/main/java/agrofarm/OperationRecord.java`) | Конструктор `OperationRecord` | `tests/domain/test_operation_record.py`: окрема відмова на кожне порожнє поле |
| Додавання відхиляє null, ID, що вже існує, та операцію іншого поля (`src/main/java/agrofarm/Field.java`) | `Field.createOperation` | `tests/domain/test_field.py`: запис, кеш і власник незмінні |
| Зміна вимагає непорожній ID та операцію, незмінний ID має збігатися, запис мусить існувати й належати полю (`src/main/java/agrofarm/Field.java`) | `Field.updateOperation` | `tests/domain/test_field.py`: відмова не змінює БД-підставу й кеш |
| Видалення вимагає непорожній ID і наявний запис поля-власника (`src/main/java/agrofarm/Field.java`) | `Field.deleteOperation` | `tests/domain/test_field.py`: відмова не змінює список і сховище |
| `FieldWork` завершується тільки один раз, за наявності поля, сезону й операції цього поля; інакше лишається `PLANNED` (`src/main/java/agrofarm/FieldWork.java`, `docs/state.mmd`) | `FieldWork.complete` | `tests/domain/test_field_work.py`: кожен дефектний випадок лишає стан незмінним |
| Облік вимагає поле, непорожній сезон та ID квитанції (`src/main/java/agrofarm/Storekeeper.java`, `Field.java`) | `Storekeeper` і `Field.validateHarvest` | `tests/domain/test_storekeeper.py`, `tests/domain/test_field.py`: сума врожаю незмінна |
| Кількість врожаю має бути скінченною та додатною (`src/main/java/agrofarm/Field.java`) | `Field.validateHarvest` | `tests/domain/test_field.py`: нуль, від'ємне й нескінченне значення не змінюють суму |
| Повторний ID квитанції відхиляється (`src/main/java/agrofarm/Field.java`) | `Field.validateHarvest` | `tests/domain/test_field.py`: повтор не змінює облік |
| Повтор тієї самої комбінації сезону й кількості поля відхиляється незалежно від квитанції (`src/main/java/agrofarm/Field.java`) | `Field.validateHarvest` | `tests/domain/test_field.py`: повтор не змінює облік |
| Відсутні сезонні дані не перетворюються на нульову урожайність (`src/main/java/agrofarm/CropYieldAnalysis.java`) | `CropYieldAnalysis` | `tests/domain/test_crop_yield_analysis.py` |
| Некоректний JSON відхиляється з `400`; mismatch ID у PUT відхиляється з `409`; відсутня операція дає `404`; помилка БД — `503` (`specs/005-agrofarm-mvc-web/contracts/http-api.md`) | Наявний маршрут, контролер і вигляд | Для кожного маршруту: запит-відмова з перевіркою HTTP-коду та незмінності стану |

### Key Entities *(include if feature involves data)*

- **Поле (`Field`)**: агрегат із незмінними ID та назвою; володіє технічними операціями, планами культур і обліком урожаю.
- **Технічна операція (`TechOperation`)**: має стабільний ID, тип, стан і єдине поле-власника.
- **Запис операції (`OperationRecord`)**: значення ID, типу, стану та пов'язаного поля для збереження.
- **Результат (`OperationResult`)**: успіх або категоризована відмова з повідомленням; не містить HTTP-статусу.
- **Сервіс (`TechOperationStore`)**: контракт для читання та змін операцій; реалізація SQLite є його окремим адаптером.
- **Польова робота й надходження врожаю**: наявні стани й значення класів `FieldWork`, `FieldWorkStatus`, `Storekeeper` та `Field`; нові сутності не вводяться.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Усі наявні доменні класи та всі чотири CRUD-маршрути мають відповідні рядки в таблиці поведінки; кожен рядок має посилання на джерело та спосіб перевірки.
- **SC-002**: 100% відхилених доменних змін у тестах залишають модель і сховище без змін.
- **SC-003**: Для кожного API-маршруту перевірені успішна відповідь і принаймні одна відповідна відмова з точним HTTP-статусом; українські повідомлення не змінені.
- **SC-004**: Повний набір тестів проходить однією задокументованою командою в середовищі без попереднього виробничого файла БД; тестові перевірки SQLite використовують окремі тимчасові файли й не залишають даних після завершення.
- **SC-005**: Клас-ціле успішно тестується з підставним сервісом без запуску SQLite; збереження та HTTP-перевірки лишаються окремими перевірками.
- **SC-006**: Після перенесення кожен зі статичних файлів збігається з Java-оригіналом побайтно, а вебсервер доступний на тому самому порту 8080.
- **SC-007**: Зміст README, дозволених UML-діаграм і CRC-таблиці відповідає фактичній Python-реалізації; `docs/crc.xlsx` і `docs/usecase.puml` залишаються незміненими.

## Assumptions

- Поточна гілка лишається `individual`; усю роботу в Git MUST виконувати в поточній гілці без створення нової гілки.
- Відсутній і `target/agrofarm.db`, і `data/agrofarm.db` означає перший запуск із порожньою БД. Якщо `target/agrofarm.db` існує, а `data/agrofarm.db` ще не існує, записи зберігаються в `data/agrofarm.db` без зміни даних; якщо destination уже існує, він не змінюється й Java-файл ігнорується.
- Інтерфейси й межі MVC зберігаються; використання окремої DI-бібліотеки не обов'язкове, оскільки Конституція дозволяє явне впровадження через конструктор.
- Тестування статичних ресурсів перевіряє незмінність файлів і їхню видачу; браузерне візуальне оформлення перевіряється вручну.
- У коді Python зберігаються назви всіх класів, у тому числі наявної реалізації з назвою `JavalinAgrofarmWebServer`, хоча її вебфреймворк замінюється відповідником, визначеним Конституцією.
