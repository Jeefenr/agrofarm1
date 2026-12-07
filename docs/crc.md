| Клас | Обов'язки | Співвиконавці |
|---|---|---|
| `Field` | Володіє технічними операціями, перевіряє доменні правила й координує CRUD-сховище | `TechOperation`, `TechOperationStore`, `OperationResult` |
| `TechOperation` | Зберігає ID, тип, стан і власника операції | `Field` |
| `OperationRecord` | Незмінно представляє рядок таблиці технічних операцій | `TechOperationStore`, `Field` |
| `OperationResult` | Описує успіх, категорію відмови, повідомлення й записи | `Field`, `AgrofarmController`, `AgrofarmWebView` |
| `TechOperationStore` | Визначає контракт читання й змін технічних операцій | `SQLiteTechOperationStore`, `Field` |
| `SQLiteTechOperationStore` | Виконує параметризований SQLite CRUD і сортування | `sqlite3`, `OperationRecord` |
| `AgrofarmController` | Передає запити моделі й результати вигляду | `Field`, `AgrofarmWebView` |
| `AgrofarmWebView` | Перетворює предметний результат на HTTP-статус і JSON | `OperationResult` |
| `JavalinAgrofarmWebServer` | Реєструє FastAPI-маршрути, Pydantic-моделі й StaticFiles | `AgrofarmController`, `AgrofarmWebView` |
| `AgrofarmWebServer` | Визначає абстракцію запуску й зупинки сервера | `JavalinAgrofarmWebServer` |
| `AgrofarmWebModule` | Зв'язує абстракцію сервера з FastAPI-реалізацією | `AgrofarmWebServer`, `JavalinAgrofarmWebServer` |
| `DatabaseModule` | Створює каталог і БД, зберігаючи наявний destination | `SQLiteTechOperationStore` |
| `FieldIdentityModule` | Визначає початкові ID і назву поля | `Field` |
| `FarmParticipant` | Зберігає спільні дані учасника й вибір сезону | `Agronomist`, `Operator`, `Storekeeper` |
| `Agronomist` | Планує сівозміну й запитує аналіз врожайності | `FarmParticipant`, `Field`, `CropYieldAnalysis` |
| `Operator` | Планує польову роботу та передає модельований прогноз | `FarmParticipant`, `FieldWork`, `WeatherService` |
| `Storekeeper` | Перевіряє й обліковує надходження врожаю | `FarmParticipant`, `Field` |
| `FieldWork` | Перевіряє умови й одноразово завершує польову роботу | `Field`, `TechOperation`, `WeatherService`, `FieldWorkStatus` |
| `FieldWorkStatus` | Фіксує стан польової роботи `PLANNED` або `COMPLETED` | `FieldWork` |
| `CropYieldAnalysis` | Порівнює лише наявні дані врожайності за сезон | `Field` |
| `WeatherService` | Надає необов'язковий модельований погодний контекст | `Operator`, `FieldWork` |
| `IWorkPlan` | Визначає спільний контракт вибору сезону | `FarmParticipant` |
| `DemoMain` | Створює сховище, композицію застосунку, друкує адресу й запускає сервер | `DatabaseModule`, `Field`, `AgrofarmController`, `AgrofarmWebModule` |
