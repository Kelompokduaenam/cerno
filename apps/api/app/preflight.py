"""Check local dependencies without uploading files or changing database rows."""
import os
import subprocess

from sqlalchemy import text

from app.config import settings
from app.db import SessionLocal
from app.ocr.infrastructure.storage import _blob_service, _queue_service


def main() -> int:
    failed = []
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
            revision = db.execute(text("SELECT version_num FROM alembic_version")).scalar_one()
        print(f"PostgreSQL + migrasi: OK ({revision})")
    except Exception:
        failed.append("PostgreSQL/migrasi")
    try:
        service = _blob_service()
        service.get_service_properties(connection_timeout=3, read_timeout=3, retry_total=0)
        queue = _queue_service()
        queue.get_service_properties(connection_timeout=3, read_timeout=3, retry_total=0)
        print("Blob + Queue: OK")
    except Exception:
        failed.append("Blob/Queue")
    try:
        environment = os.environ.copy()
        if settings.tessdata_prefix:
            environment["TESSDATA_PREFIX"] = settings.tessdata_prefix
        result = subprocess.run([settings.tesseract_cmd, "--list-langs"], capture_output=True, text=True, env=environment, timeout=10, check=True)
        languages = set(result.stdout.split())
        if not set(settings.tesseract_lang.split("+")) <= languages:
            raise ValueError("Missing languages")
        print("Tesseract + bahasa: OK")
    except Exception:
        failed.append("Tesseract/bahasa")
    print("Penilaian: baseline-rules-v1; model terlatih belum tersedia")
    if failed:
        print("Belum siap: " + ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
