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
