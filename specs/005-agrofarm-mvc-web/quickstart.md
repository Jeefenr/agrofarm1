# Перевірка та запуск

## Передумови

- JDK 21
- Maven 3.x
- Браузер і доступність локального порту 8080

## Збірка й тести

У корені репозиторію:

```sh
mvn test
mvn clean package
```

Очікувано: модульні та інтеграційні тести проходять, Maven створює пакет застосунку без помилок компіляції.

## Запуск сторінки

```sh
mvn exec:java
```

Очікувано: застосунок запускає локальний сервер на порту 8080. Відкрити [http://localhost:8080/](http://localhost:8080/); сторінка показує список із бази або порожній стан. У файловій базі `target/agrofarm.db` не створюються синтетичні операції.

## Перевірка API

В іншому терміналі:

```sh
curl -i http://localhost:8080/api/agrofarm
curl -i -X POST http://localhost:8080/api/agrofarm \
  -H 'Content-Type: application/json' \
  -d '{"operationId":"OP-005-001","operationType":"оранка"}'
curl -i http://localhost:8080/api/agrofarm
curl -i -X PUT http://localhost:8080/api/agrofarm/OP-005-001 \
  -H 'Content-Type: application/json' \
  -d '{"operationId":"OP-005-001","operationType":"культивація"}'
curl -i -X DELETE http://localhost:8080/api/agrofarm/OP-005-001
curl -i -X DELETE http://localhost:8080/api/agrofarm/OP-005-001
```

Очікувано: GET повертає масив із чотирма полями; POST — `201`; другий GET показує новий запис зі станом `NOT_PLANNED` і власником `F-01`; PUT і перший DELETE повертають `200` та JSON `message`; повторний DELETE повертає `404` з JSON `message`. Формат контракту описано в [contracts/http-api.md](contracts/http-api.md).

Для перевірки відмов окремо надіслати повторний POST з тим самим ID (очікується `409`), порожній `operationType` (очікується `400`) і PUT, де ID у тілі відрізняється від ID у шляху (очікується `409`). Якщо сховище недоступне під час запиту, очікується `503` із `message`, а сторінка не повинна показувати порожній список замість помилки.

Перевірити в UI, що після успішних змін список повторно завантажено з сервера, на вузькому екрані таблиця має горизонтальне прокручування, а значення, схожі на HTML, показуються як текст. Зупинити сервер стандартним перериванням процесу.
