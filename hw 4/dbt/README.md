# dbt

ClickHouse: localhost:8123, default / homework. dbt-core 1.10.13, dbt-clickhouse 1.9.4.

```bash
pip install -r requirements.txt
make build
make lint
make docs
```

Docs: localhost:8081. Витрины: день/штат, категории, штаты, клиенты, часы, мерчанты.
Макрос amount_bucket: <100, 100–500, ≥500. Тесты: ключи, NULL, допустимые значения, суммы, доли и границы сегментов.
CP03/RF04 и parsing-диагностика отключены из-за особенностей ClickHouse; SQL проверяется dbt build.
