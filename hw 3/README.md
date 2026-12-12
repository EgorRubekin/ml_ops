# HW 3

Airflow: переобучение, добавление месяца и DQ.

```bash
docker compose up -d --build
docker compose run --rm producer python -m app.producer /project/data/train.csv --rate 100
```

CSV — в `../data`. Запускать один стенд HW 2–5 одновременно.

Airflow: localhost:8080, admin. Пароль:

```bash
docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt
```

DAG: fraud_retraining, fraud_monthly_data, fraud_data_quality. Ручной запуск — через UI.
Окно: два месяца train, один validation. Публикация при AP не ниже текущей модели. Scorer обновляется без рестарта.
Добавляется до 1000 строк, история — три года; повтор не дублирует месяц.
DQ: ID, время, сумма, метка, штат, наличие обоих классов. Отчёт — reports/dq.html.
Результаты: localhost:8501.
