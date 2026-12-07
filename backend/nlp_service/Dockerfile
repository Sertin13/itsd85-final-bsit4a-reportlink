FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

WORKDIR /app

COPY nlp_service/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd --system appuser && useradd --system --gid appuser appuser

COPY app/nlp ./shared_nlp
COPY nlp_service/app ./service

USER appuser

CMD ["uvicorn", "service.main:app", "--host", "0.0.0.0", "--port", "8080"]
