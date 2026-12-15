FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_THREAD_LIMIT=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr-eng tesseract-ocr gosu ca-certificates \
    && rm -rf /var/lib/apt/lists/* && useradd --system --uid 10001 --create-home hackflow
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && pip check
COPY hackflow ./hackflow
COPY scripts/start.sh ./start.sh
ENV HACKFLOW_DATA=/data
CMD ["sh","/app/start.sh"]
