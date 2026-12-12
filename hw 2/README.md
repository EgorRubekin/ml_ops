# HW 2

Kafka → ClickHouse. DDL и запросы — `sql/`, результат — `reports/max_category_by_state.csv`.

```bash
docker compose up -d --build
docker compose run --rm producer python -m app.producer /project/data/train.csv --rate 100
```

CSV — в `../data`. Запускать один стенд HW 2–5 одновременно.

Оптимизация: AggregatingMergeTree с argMax/max по штатам. Медиана запроса: 109.48 → 3.66 ms.

ClickHouse: localhost:8123, default / homework.
