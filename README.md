# dachnik-delivery-orm

Лабораторная работа: обработка интернет-заказов по зонам доставки ТСК «Дачник». Проект использует Python 3.12, SQLAlchemy 2, Alembic и SQLite.

## Структура

- `app/models/` — модели клиентов, зон доставки, заказов и доставок.
- `app/repositories/order_repository.py` — CRUD и предметные выборки заказов.
- `app/db/database.py` — подключение к `dachnik.db`.
- `alembic/` — миграции схемы данных.
- `main.py` — демонстрация работы репозитория.
- `Отчет_КПиР_ORM_Дачник.docx` — отчёт по лабораторной работе.
- `docs/er_diagram.png` — ER-диаграмма схемы данных.

## Установка и запуск

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python main.py
```

Для создания новой миграции после изменения моделей:

```bash
alembic revision --autogenerate -m "описание изменений"
alembic upgrade head
```

SQLite-файл создаётся в корне проекта. Для перехода на MySQL достаточно заменить URL в `alembic.ini` и `app/db/database.py`, а также установить драйвер MySQL.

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
