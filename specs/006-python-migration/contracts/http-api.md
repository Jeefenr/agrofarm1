# HTTP контракт

Базова адреса: `http://localhost:8080/api/agrofarm`.

Ключі зовнішнього JSON: `operationId`, `operationType`, `status`, `fieldId`, `message`.

## `GET /api/agrofarm`

- Успіх: `200`, масив записів або `[]`.
- Відмова сховища: `503`, `{ "message": "..." }`.

## `POST /api/agrofarm`

- Запит: `{ "operationId": "...", "operationType": "..." }`.
- Успіх: `201`, `{ "message": "..." }`.
- Відмови: `400`, `409`, `503`.

## `PUT /api/agrofarm/{id}`

- Запит: `{ "operationId": "{id}", "operationType": "..." }`.
- Успіх: `200`, `{ "message": "..." }`.
- Відмови: `400`, `404`, `409`, `503`.
- ID шляху має збігатися з ID тіла.

## `DELETE /api/agrofarm/{id}`

- Успіх: `200`, `{ "message": "..." }`.
- Відмови: `400`, `404`, `503`.

## Статичні ресурси

`GET /` віддає `index.html`, а сторінка завантажує `/script.js` і `/style.css` із FastAPI StaticFiles.

Усі помилки містять `{ "message": "українське пояснення" }`.
