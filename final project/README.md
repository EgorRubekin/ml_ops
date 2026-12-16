# Проверка сообщений

Сервис отмечает вероятный спам и сохраняет историю для оператора. Данные — UCI SMS Spam Collection, модель — TF-IDF + LogisticRegression на CPU.

```bash
docker compose up -d --build
```

UI: localhost:8502. OpenAPI: localhost:8100/docs. Grafana: localhost:3002, admin / homework. Airflow: localhost:8082, admin; пароль — `docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt`.

Streamlit → FastAPI → RabbitMQ → worker → PostgreSQL. Airflow обновляет модель и дневную витрину, Grafana показывает результаты. Схема — architecture.mmd.
DAG: spam_retraining и spam_analytics, запуск через Airflow UI. Кандидат публикуется при AP не ниже текущей модели; сервис подхватывает его без остановки.

Validation: AP 0.9599, precision 0.9023, recall 0.9160 при пороге 0.5; 1034 сообщения, seed 42. Проверены очередь, API, разметка и ETL.
One-pager — one_pager.pdf, исходник — one_pager.tex. Сборка: `pdflatex one_pager.tex`.
