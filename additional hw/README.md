# Дополнительное задание

Feast + Redis, DVC, Optuna, MLflow и MinIO. Данные синтетические.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
docker compose up -d --build
python -m scripts.demo_data
cd dvc_pipeline && dvc repro
cd ../feature_store && feast apply
```

Материализация: `feast materialize START END`, где диапазон берётся из event_timestamp в data/customer_features.parquet.
Из корня: `python -m training.train_optuna`, затем `python -m training.promote_model RUN_ID`. Проверка: `pytest -q`.

MLflow: localhost:5000. MinIO: localhost:9001, minio_admin / minio_password. Redis: localhost:6379.
История признаков исключает текущий и будущие заказы. HPO пишет nested runs с average precision; PyFunc возвращает вероятность CatBoost, Registry использует alias Champion.
