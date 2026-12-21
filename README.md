# dachnik-delivery-orm

Проект системы обработки интернет-заказов по зонам доставки ТСК «Дачник» (ЛР №4 + ЛР №5 по дисциплине «Командное проектирование и разработка»).

Стек: Python 3.12, SQLAlchemy 2, Alembic, SQLite, FastAPI, Pydantic v2, Uvicorn.

## Структура

- `app/models/` — ORM-модели клиентов, зон доставки, заказов и доставок (ЛР №4).
- `app/repositories/` — репозитории `CustomerRepository`, `DeliveryZoneRepository`, `OrderRepository`.
- `app/schemas/` — Pydantic-схемы запросов и ответов (ЛР №5).
- `app/services/` — сервисный слой с бизнес-логикой и расчётом стоимости доставки (ЛР №5).
- `app/controllers/` — REST-контроллеры (`APIRouter`) для `/customers`, `/zones`, `/orders` (ЛР №5).
- `app/dependencies.py` — внедрение зависимостей (`get_db`, сервисы).
- `app/db/database.py` — подключение к `dachnik.db`.
- `app/main.py` — точка входа FastAPI и глобальные обработчики ошибок.
- `alembic/` — миграции схемы данных.
- `main.py` — консольная демонстрация работы репозитория (ЛР №4).
- `docs/` — ER-диаграмма и скриншоты.
- `Отчет_КПиР_ORM_Дачник_со_скриншотами.docx` — отчёт по ЛР №4.
- `Отчет_КПиР_ЛР5_REST_API_Дачник.docx` — отчёт по ЛР №5.

## Установка и запуск

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
```

### Запуск REST API (ЛР №5)

```bash
uvicorn app.main:app --reload
```

- Базовый адрес: `http://127.0.0.1:8000`
- Интерактивная документация Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI-схема: `http://127.0.0.1:8000/openapi.json`

### Основные конечные точки API

| Метод | Путь | Описание |
|---|---|---|
| `GET` | `/` | Проверка доступности сервиса |
| `GET` / `POST` | `/customers/` | Список клиентов / создание клиента |
| `GET` / `PUT` / `PATCH` / `DELETE` | `/customers/{customer_id}` | CRUD по клиенту |
| `GET` / `POST` | `/zones/` | Список зон доставки / создание зоны |
| `GET` / `PUT` / `PATCH` / `DELETE` | `/zones/{zone_id}` | CRUD по зоне доставки |
| `GET` / `POST` | `/orders/` | Список заказов (с фильтрами `status`, `is_paid`) / создание заказа |
| `GET` | `/orders/non-standard` | Нетиповые заказы (`вес > 1500 кг` или `длина > 4 м`) |
| `GET` / `PUT` / `PATCH` / `DELETE` | `/orders/{order_id}` | CRUD по заказу (с вложенными `customer` и `delivery`) |
| `PATCH` | `/orders/{order_id}/status` | Смена статуса заказа с проверкой допустимых значений |
| `GET` | `/orders/{order_id}/calculate-delivery` | Предварительный расчёт стоимости доставки |
| `POST` | `/orders/{order_id}/delivery` | Оформление доставки с авторасчётом стоимости |

### Формула расчёта стоимости доставки

`итог = base_tariff + loaders_count * 500 + ((floor - 1) * 300 если нет грузового лифта) + (350 если есть отрезные товары)`

Если вес заказа превышает `1500 кг` или максимальная длина превышает `4 м`, заказ помечается как нетиповой (`is_non_standard: true`) и при оформлении доставки переводится в статус `«На расчёте»`.

### Миграции

```bash
alembic revision --autogenerate -m "описание изменений"
alembic upgrade head
```

### Консольная демонстрация (ЛР №4)

```bash
python main.py
```

## ER-диаграмма

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--o| DELIVERIES : has
    DELIVERY_ZONES ||--o{ DELIVERIES : contains

    CUSTOMERS {
        int id PK
        string full_name
        string phone
        string vk_id UK
    }
    ORDERS {
        int id PK
        string external_number UK
        int customer_id FK
        float total_amount
        float total_weight_kg
        float max_length_m
        boolean has_cut_items
        boolean is_paid
        string status
    }
    DELIVERY_ZONES {
        int id PK
        string name UK
        float base_tariff
        text polygon_geojson
    }
    DELIVERIES {
        int id PK
        int order_id FK
        int zone_id FK
        string address
        int floor
        boolean has_freight_lift
        int loaders_count
        float calculated_cost
        string doc_number
    }
```
