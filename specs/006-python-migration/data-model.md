# Модель даних перенесення

## Field

- Поля: `field_id: str`, `name: str`, посилання на `TechOperationStore`, колекція операцій.
- Початкові значення: `F-01`, `Північне поле`.
- Правила: ID і назва непорожні.
- Зв'язки: нуль або багато `TechOperation`.

## TechOperation

- Поля: `operation_id: str`, `operation_type: str`, `status: str`, посилання на власника поля.
- Початковий статус створення: `NOT_PLANNED`.
- Правила: ID і тип непорожні; редагування змінює лише тип.
- Власник: лише поле `F-01`.

## OperationRecord

- Незмінне представлення: `operation_id`, `operation_type`, `status`, `field_id`.
- Усі поля обов'язкові й непорожні.
- Є первинним записом таблиці `tech_operations`.

## OperationResult

- Поля: `success: bool`, категорія відмови, українське повідомлення, успішні записи.
- Не містить HTTP-коду.
- Помилка сховища відрізняється від предметної відмови.

## TechOperationStore

- Контракт: `read`, `create`, `update`, `delete`.
- Реалізація: `SQLiteTechOperationStore`.
- Фізична БД: `data/agrofarm.db`.
- Таблиця: `tech_operations(operation_id PRIMARY KEY, operation_type, status, field_id)`.
- Читання відсортовано за `operation_id`.

## Додаткові наявні доменні сутності

`FarmParticipant`, `Agronomist`, `Operator`, `Storekeeper`, `FieldWork`, `FieldWorkStatus`, `IWorkPlan`, `CropYieldAnalysis`, `WeatherService`, `AgrofarmController`, `AgrofarmWebView`, `AgrofarmWebServer`, `JavalinAgrofarmWebServer`, `DatabaseModule`, `FieldIdentityModule`, `AgrofarmWebModule`, `DemoMain` зберігають власні контракти й відповідальності з наявного Java-коду.
