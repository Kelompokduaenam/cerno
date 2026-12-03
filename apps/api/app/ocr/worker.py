"""Run with `python -m app.ocr.worker` from apps/api."""

import logging
import os
import subprocess
import tempfile
import time
from pathlib import Path

from sqlalchemy.orm import Session

from app.config import settings
from app.db import SessionLocal, utcnow

from .domain import is_accessible
from .infrastructure.models import OcrJob
from .infrastructure.storage import delete_screenshot, download_screenshot, get_queue_client


logger = logging.getLogger(__name__)


def extract_text(image_bytes: bytes) -> str:
    """Tesseract receives a temporary local image; no input is logged."""
    with tempfile.TemporaryDirectory(prefix="cerno-ocr-") as directory:
        image_path = Path(directory) / "image.png"
        image_path.write_bytes(image_bytes)
        environment = os.environ.copy()
        if settings.tessdata_prefix:
            environment["TESSDATA_PREFIX"] = settings.tessdata_prefix
        result = subprocess.run(
            [settings.tesseract_cmd, str(image_path), "stdout", "-l", settings.tesseract_lang],
            capture_output=True,
            timeout=90,
            check=False,
            env=environment,
        )
    if result.returncode != 0:
        raise RuntimeError("OCR_PROCESS_FAILED")
    return result.stdout.decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n").strip()[:20_000]


def _process_job(db: Session, job_id: str) -> bool:
    from datetime import timedelta
    from uuid import uuid4
    from sqlalchemy import select
    from azure.core.exceptions import ResourceNotFoundError
    from app.db import as_utc
    from .infrastructure.models import BlobDeletion
    now = utcnow()
    job = db.scalar(select(OcrJob).where(OcrJob.id == job_id).with_for_update())
    if job is None:
        db.rollback()
        return True
    if as_utc(job.expires_at) <= now:
        db.rollback()
        return True
    if job.status in {"completed", "failed"}:
        db.rollback()
        return True
    if (job.lease_until and as_utc(job.lease_until) > now) or (job.next_attempt_at and as_utc(job.next_attempt_at) > now):
        db.rollback()
        return False
    if job.attempts >= 3:
        job.status = "failed"
        job.error_code = "OCR_RETRY_EXHAUSTED"
        db.commit()
        return True
    lease = str(uuid4())
    job.attempts += 1
    job.lease_token = lease
    job.lease_until = now + timedelta(minutes=5)
    job.status = "processing"
    key = job.object_key
    db.commit()
    extracted, code, transient = None, None, False
    try:
        extracted = extract_text(download_screenshot(key))
        if not extracted:
            code = "OCR_EMPTY_TEXT"
    except (ResourceNotFoundError, FileNotFoundError):
        code = "OCR_BLOB_NOT_FOUND"
    except (subprocess.TimeoutExpired, RuntimeError):
        code = "OCR_PROCESS_FAILED"
    except Exception:
        transient = True
    db.expire_all()
    job = db.scalar(select(OcrJob).where(OcrJob.id == job_id).with_for_update())
    if not job or job.lease_token != lease or not job.lease_until or as_utc(job.lease_until) <= utcnow() or as_utc(job.expires_at) <= utcnow():
        db.rollback()
        return False
    job.lease_token = None
    job.lease_until = None
    if transient and job.attempts < 3:
        job.status = "queued"
        job.next_attempt_at = utcnow() + timedelta(seconds=30 * job.attempts)
        db.commit()
        return False
    if transient:
        code = "OCR_RETRY_EXHAUSTED"
    job.status = "failed" if code else "completed"
    job.error_code = code
    job.extracted_text = None if code else extracted
    marker = db.get(BlobDeletion, key)
    if marker:
        marker.due_at = utcnow()
    else:
        db.add(BlobDeletion(object_key=key, due_at=utcnow()))
    db.commit()
    try:
        delete_screenshot(key)
        marker = db.get(BlobDeletion, key)
        if marker:
            db.delete(marker)
        db.commit()
    except Exception:
        db.rollback()
        logger.warning("ocr_blob_delete_pending")
    return True


def run_worker_once() -> bool:
    if settings.ocr_backend == 'local-postgres':
        from sqlalchemy import select, or_
        now = utcnow()
        with SessionLocal() as db:
            job = db.scalar(select(OcrJob).where(
                OcrJob.enqueued_at.is_not(None), OcrJob.expires_at > now,
                OcrJob.status.in_(['queued', 'processing']),
                or_(OcrJob.lease_until.is_(None), OcrJob.lease_until <= now),
                or_(OcrJob.next_attempt_at.is_(None), OcrJob.next_attempt_at <= now),
            ).order_by(OcrJob.enqueued_at, OcrJob.id).limit(1).with_for_update(skip_locked=True))
            if job is None:
                return False
            # Keep this row locked until _process_job commits its lease.
            _process_job(db, job.id)
            return True
    queue = get_queue_client()
    message = next(iter(queue.receive_messages(messages_per_page=1, visibility_timeout=300)), None)
    if message is None:
        return False
    from uuid import UUID
    try:
        UUID(message.content)
    except (ValueError, TypeError, AttributeError):
        queue.delete_message(message.id, message.pop_receipt)
        logger.warning("ocr_invalid_queue_message")
        return True
    with SessionLocal() as db:
        acknowledge = _process_job(db, message.content)
        if not acknowledge:
            from app.db import as_utc
            job = db.get(OcrJob, message.content)
            due = job.lease_until or job.next_attempt_at if job else None
            delay = max(1, min(300, int((as_utc(due) - utcnow()).total_seconds()) + 1)) if due else 30
            queue.update_message(message.id, message.pop_receipt, visibility_timeout=delay)
    if acknowledge:
        queue.delete_message(message.id, message.pop_receipt)
    return True


def run_worker_forever(poll_interval: float = 2.0) -> None:
    delay = poll_interval
    while True:
        try:
            processed = run_worker_once()
            delay = poll_interval
        except KeyboardInterrupt:
            return
        except Exception:
            logger.warning("ocr_worker_dependency_unavailable")
            processed = False
            delay = min(30, max(5, delay * 2))
        if not processed:
            time.sleep(delay)


if __name__ == "__main__":
    from app.operations import configure
    configure("ocr-worker")
    run_worker_forever()
