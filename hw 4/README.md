# HW 4

dbt: staging, шесть витрин, макросы и тесты.

```bash
docker compose up -d --build
docker compose run --rm producer python -m app.producer /project/data/train.csv --rate 100
```

CSV — в `../data`. Запускать один стенд HW 2–5 одновременно.

Далее — команды из [dbt/README.md](dbt/README.md). Лог и граф — `reports/`.
