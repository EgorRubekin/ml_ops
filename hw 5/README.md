# HW 5

Prometheus и Grafana.

```bash
docker compose up -d --build
docker compose run --rm producer python -m app.producer /project/data/train.csv --rate 100
```

CSV — в `../data`. Запускать один стенд HW 2–5 одновременно.

Grafana: localhost:3000, admin / homework. Prometheus: localhost:9090.
Дашборды: скоринг, запись результатов, система, бизнес/версии. Метрики — TPS, задержки, фрод, скоры и ошибки входа.
Фильтры — штат и мерчант. Алерты — фрод >25% и отсутствие потока >60 секунд.
Смена модели отмечается на графике после fraud_monthly_data → fraud_retraining.
Конфигурация — monitoring/.
