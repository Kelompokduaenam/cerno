FROM python:3.13.14-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PYTHONPATH=/app/apps/api \
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpsl5 tesseract-ocr tesseract-ocr-ind tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 10001 cerno && useradd --uid 10001 --gid cerno --no-create-home cerno \
    && mkdir -p /app/.local/logs /app/.local/ocr && chown 10001:10001 /app/.local/logs /app/.local/ocr && chmod 700 /app/.local/ocr
WORKDIR /app/apps/api
COPY deploy/linux/requirements.txt apps/api/requirements-ai.txt ./
RUN pip install -r requirements.txt -r requirements-ai.txt
COPY apps/api/app ./app
COPY apps/api/migrations ./migrations
COPY apps/api/alembic.ini ./
COPY deploy/linux/cleanup_loop.py /app/cleanup_loop.py
COPY deploy/linux/verify_models.py /app/verify_models.py
# Archives extracted by the private deployment handler can contain 0700 dirs.
# Normalize public source only; runtime models/data/secrets are separate mounts.
RUN find /app/apps/api/app /app/apps/api/migrations -type d -exec chmod 755 {} +
USER 10001:10001
RUN python -c "from app.ai.registry import registry"
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--no-access-log", "--proxy-headers", "--forwarded-allow-ips", "*"]
