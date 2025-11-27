# Mini CRM - Распределение лидов между операторами

Сервис автоматического распределения обращений лидов между операторами с учётом весов и лимитов нагрузки.

## Запуск проекта

### Docker

```bash
cp .env.template .env
docker compose up --build
```

### Локально

```bash
pip install -r requirements.txt
cd src && uvicorn app.main:app --reload
```

После запуска API документация доступна по адресу: http://127.0.0.1:8000/docs

## Модель данных

### Сущности и их связи

**Lead** (лид) идентифицируется по `external_id` и связан с **Contact** (обращениями) связью 1:N – один лид может иметь множество обращений.

Каждое обращение приходит из определённого **Source** (источника) – связь N:1, и назначается на **Operator** (оператора) – связь N:1.

Операторы связаны с источниками через **OperatorSource** связью M:N, где указывается `weight` – вес для распределения трафика.

Оператор имеет лимит нагрузки (`max_load`) и флаг активности (`is_active`). Обращение имеет статус `active`/`closed` – при закрытии нагрузка оператора уменьшается.

## Алгоритм распределения

### 1. Идентификация лида

Лид определяется по полю `external_id` (уникальный внешний идентификатор — телефон, email, ID из внешней системы). Если лид с таким `external_id` не найден — создаётся новый.

### 2. Выбор оператора

При создании обращения система:

1. **Находит операторов источника** — тех, кто назначен на данный источник через `OperatorSource`
2. **Фильтрует доступных** по условиям:
   - `is_active = true` — оператор активен
   - `current_load < max_load` — не превышен лимит нагрузки
3. **Выбирает оператора по весам** — случайный выбор с вероятностью `weight / sum(weights)`

### 3. Учёт нагрузки

**Нагрузка оператора** = количество обращений со статусом `active`, назначенных на этого оператора.

При закрытии обращения (статус `closed`) нагрузка уменьшается, и оператор может принимать новые обращения.

### 4. Отсутствие доступных операторов

Если нет подходящих операторов (все заняты или неактивны), обращение создаётся **без назначенного оператора** (`operator_id = null`). Это позволяет не терять обращения и назначить оператора позже.

## Примеры использования

### 1. Создание операторов

```bash
curl -X POST http://localhost:8000/api/v1/operators \
  -H "Content-Type: application/json" \
  -d '{"name": "Оператор 1", "is_active": true, "max_load": 5}'

curl -X POST http://localhost:8000/api/v1/operators \
  -H "Content-Type: application/json" \
  -d '{"name": "Оператор 2", "is_active": true, "max_load": 10}'
```

### 2. Создание источника с весами операторов

```bash
curl -X POST http://localhost:8000/api/v1/sources \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Telegram Bot",
    "description": "Бот в Telegram",
    "operators": [
      {"operator_id": 1, "weight": 10},
      {"operator_id": 2, "weight": 30}
    ]
  }'
```

При таких весах Оператор 1 получит ~25% трафика, Оператор 2 — ~75%.

### 3. Регистрация обращения

```bash
curl -X POST http://localhost:8000/api/v1/contacts \
  -H "Content-Type: application/json" \
  -d '{
    "lead_external_id": "user123",
    "lead_name": "Иван Петров",
    "source_id": 1,
    "message": "Хочу узнать о продукте"
  }'
```

### 4. Закрытие обращения

```bash
curl -X PATCH http://localhost:8000/api/v1/contacts/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "closed"}'
```

## Технологии

- Python 3.11+
- FastAPI
- SQLAlchemy 2.0 (async)
- SQLite (aiosqlite)
- Pydantic v2
