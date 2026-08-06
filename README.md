# Payments API

Асинхронный сервис процессинга платежей с поддержкой idempotency, outbox-паттерна, retry и dead-letter queue.

## Основные возможности

- `POST /api/v1/payments` — создание платежа
- `GET /api/v1/payments/{payment_id}` — получение статуса платежа
- `X-API-Key` — статический API-ключ для аутентификации
- `Idempotency-Key` — защита от дублирования запросов
- Асинхронная публикация событий через outbox
- Consumer обработки платежей из RabbitMQ
- Эмуляция обработки платежа: 2-5 секунд, 90% успеха, 10% ошибка
- Retry для потребителя и DLQ для окончательных ошибок
- Webhook уведомления клиента о результате обработки

## Технологии

- FastAPI
- Pydantic v2
- SQLAlchemy 2.0 (async)
- PostgreSQL
- RabbitMQ
- FastStream
- Alembic
- Docker / docker-compose

## Архитектура

- `app/api` — HTTP API
- `app/core` — настройки, база, unit of work и исключения
- `app/models` — ORM-модели `Payment` и `Outbox`
- `app/repositories` — слой доступа к данным
- `app/schemas` — Pydantic-схемы
- `app/services/payment.py` — логика создания платежа и outbox
- `app/services/outbox_publisher.py` — публикация сообщений payments.new
- `app/consumer.py` — обработка сообщений, retry и DLQ

## Запуск через Docker

```bash
docker compose up --build -d
```

Сервис запускается на `http://localhost:5000`.

## Конфигурация

Переменные окружения устанавливаются в `docker-compose.yml`.

Основные переменные:

- `DATABASE_HOST`
- `DATABASE_PORT`
- `DATABASE_NAME`
- `DATABASE_USER`
- `DATABASE_PASSWORD`
- `RABBIT_HOST`
- `RABBIT_PORT`
- `RABBIT_USER`
- `RABBIT_PASSWORD`
- `API_KEY`

## Миграции

```bash
alembic upgrade head
```

## API

### Заголовки

Для всех запросов к API необходимо передавать:

- `X-API-Key: very-secret-api-key`

Для создания платежа также обязательный заголовок:

- `Idempotency-Key: <unique-key>`

### Создание платежа

`POST /api/v1/payments`

Пример тела запроса:

```json
{
  "amount": 100.50,
  "currency": "RUB",
  "description": "Order payment",
  "meta": {"order_id": "123"},
  "webhook_url": "https://example.com/webhook"
}
```

Ответ:

- `202 Accepted`
- в теле: `id`, `status`, `created_at`

### Получение платежа

`GET /api/v1/payments/{payment_id}`

Возвращает всю информацию по платежу.

## Поведение сервиса

1. При создании платежа записывается сущность `payments` и создаётся событие в таблице `outbox`
2. `outbox_publisher` публикует события из таблицы `outbox` в очередь `payments.new`
3. Consumer обрабатывает сообщение из `payments.new`
4. Платёж проходит имитацию обработки (`2-5 секунд`) и получает статус `succeeded` или `failed`
5. Если consumer не может обработать сообщение, он повторяет попытку до 3 раз
6. Сообщения, не обработанные после 3 попыток, попадают в DLQ `payments.dlq`
7. После изменения статуса consumer отправляет webhook на `webhook_url`

## Примеры curl

Создание платежа:

```bash
curl -X POST http://localhost:5000/api/v1/payments \
  -H "X-API-Key: very-secret-api-key" \
  -H "Idempotency-Key: abc123" \
  -H "Content-Type: application/json" \
  -d '{"amount": 1.00, "currency": "RUB", "description": "Test payment", "meta": {"foo":"bar"}, "webhook_url": "https://example.com/webhook"}'
```

Получение платежа:

```bash
curl -X GET http://localhost:5000/api/v1/payments/1 \
  -H "X-API-Key: very-secret-api-key"
```

## Проверка

- Убедитесь, что при создании платежа создаются записи в `payments` и `outbox`
- Убедитесь, что consumer получает сообщение из `payments.new`
- Убедитесь, что после обработки платежа его статус меняется
- Убедитесь, что сообщения попадают в DLQ после 3 неудачных попыток обработки

## Примечания

- Валидные валюты: `RUB`, `USD`, `EUR`
- Статусы платежа: `pending`, `succeeded`, `failed`
- `Idempotency-Key` гарантирует одноразовое создание платежа
- В `docker-compose.yml` уже настроены `postgres:16-alpine` и `rabbitmq:3-management`
