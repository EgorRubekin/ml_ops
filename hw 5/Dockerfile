FROM python:3.11-slim
WORKDIR /project
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PYTHONPATH=/project PYTHONUNBUFFERED=1
CMD ["python", "-m", "app.scorer"]
