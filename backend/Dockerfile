FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HERMENEUS_DATA_DIR=/app/data \
    HERMENEUS_DB_PATH=/app/data/hermeneus.db \
    PRIVATE_UPLOAD_DIR=/app/data/private_uploads

WORKDIR /app

RUN addgroup --system hermeneus && adduser --system --ingroup hermeneus hermeneus

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

RUN mkdir -p /app/data/private_uploads && chown -R hermeneus:hermeneus /app

USER hermeneus

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import os, urllib.request; port = os.getenv('PORT', '8000'); urllib.request.urlopen(f'http://127.0.0.1:{port}/api/health', timeout=3)"

# Single worker matches SQLite + in-memory rate limiter guarantees and honors provider PORT.
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
