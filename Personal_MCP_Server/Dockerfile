
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN useradd --create-home appuser && mkdir /data && chown appuser /data

COPY database.py audit.py permissions.py confirmations.py server.py ./

USER appuser
ENV MCP_DB_PATH=/data/personal_data.db
VOLUME /data

CMD ["python", "server.py"]
