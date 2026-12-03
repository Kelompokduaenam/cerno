"""Independent OCR expiry and retryable Blob deletion."""
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db import utcnow
from .infrastructure.models import OcrJob, BlobDeletion
from .infrastructure.storage import delete_screenshot, expired_objects

def cleanup_expired(db: Session) -> int:
    from app.config import settings
    from .infrastructure.local_storage import path_for
    if settings.ocr_backend == 'local-postgres':
        for job in db.scalars(select(OcrJob).where(OcrJob.status.in_(['queued', 'processing'])).with_for_update(skip_locked=True)):
            if not path_for(job.object_key).exists():
                job.status = 'failed'
                job.error_code = 'OCR_BLOB_NOT_FOUND'
                job.lease_token = None
                job.lease_until = None
        db.commit()
    removed = 0
    while True:
        jobs = db.scalars(select(OcrJob).where(OcrJob.expires_at <= utcnow()).limit(100).with_for_update()).all()
        if not jobs:
            break
        for job in jobs:
            marker = db.get(BlobDeletion, job.object_key)
            if marker:
                marker.due_at = utcnow()
            else:
                db.add(BlobDeletion(object_key=job.object_key, due_at=utcnow()))
            db.delete(job)
            removed += 1
        db.commit()
    # Include terminal jobs created before the migration or during an upload failure.
    for job in db.scalars(select(OcrJob).where(OcrJob.status.in_(['completed','failed']))).yield_per(100):
        marker = db.get(BlobDeletion, job.object_key)
        if marker:
            marker.due_at = utcnow()
    db.commit()
    return removed

def cleanup_blobs(db: Session) -> dict:
    deleted, failed = 0, 0
    cursor = ''
    while True:
        markers = db.scalars(select(BlobDeletion).where(BlobDeletion.due_at <= utcnow(), BlobDeletion.object_key > cursor).order_by(BlobDeletion.object_key).limit(100)).all()
        if not markers:
            break
        for marker in markers:
            cursor = marker.object_key
            try:
                delete_screenshot(marker.object_key)
                db.delete(marker)
                db.commit()
                deleted += 1
            except Exception:
                db.rollback()
                failed += 1
    try:
        for key in expired_objects(utcnow()):
            try:
                # Persist a retry record before attempting deletion of a legacy orphan.
                if not db.get(BlobDeletion, key):
                    db.add(BlobDeletion(object_key=key, due_at=utcnow()))
                    db.commit()
                delete_screenshot(key)
                db.delete(db.get(BlobDeletion, key))
                db.commit()
                deleted += 1
            except Exception:
                db.rollback()
                failed += 1
    except Exception:
        failed += 1
    return {'blobs_removed': deleted, 'blob_failures': failed}
