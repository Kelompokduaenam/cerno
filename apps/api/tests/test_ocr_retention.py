from datetime import timedelta
from sqlalchemy import select
from app.db import utcnow
from app.ocr.infrastructure.models import OcrJob, BlobDeletion
from app.ocr.worker import _process_job
from app.ocr.cleanup import cleanup_expired, cleanup_blobs
from test_ocr import _client

def test_retry_and_duplicate_lease(monkeypatch):
    _, engine = _client(monkeypatch)
    monkeypatch.setattr("app.ocr.worker.delete_screenshot",lambda key: None)
    from sqlalchemy.orm import Session
    monkeypatch.setattr('app.ocr.worker.download_screenshot', lambda key: (_ for _ in ()).throw(OSError()))
    with Session(engine) as db:
        job=OcrJob(token_hash='x',object_key='ocr/retry.png')
        db.add(job); db.commit()
        for attempt in range(1,4):
            job.next_attempt_at=None; db.commit()
            assert _process_job(db,job.id) == (attempt==3)
            db.refresh(job)
            assert job.attempts==attempt
        assert job.status=='failed' and job.error_code=='OCR_RETRY_EXHAUSTED'
        assert _process_job(db,job.id)
        assert job.attempts==3
        job.status='processing'; job.attempts=1; job.lease_until=utcnow()+timedelta(minutes=5); db.commit()
        assert not _process_job(db,job.id)
        assert job.attempts==1

def test_stale_worker_cannot_overwrite(monkeypatch):
    _, engine = _client(monkeypatch)
    monkeypatch.setattr("app.ocr.worker.delete_screenshot",lambda key: None)
    from sqlalchemy.orm import Session
    with Session(engine) as db:
        job=OcrJob(token_hash='x',object_key='ocr/stale.png')
        db.add(job); db.commit()
        def download(key):
            from sqlalchemy import update
            with engine.begin() as conn:
                conn.execute(update(OcrJob).where(OcrJob.id==job.id).values(lease_token='replacement'))
            return b'image'
        monkeypatch.setattr('app.ocr.worker.download_screenshot', download)
        monkeypatch.setattr('app.ocr.worker.extract_text', lambda payload: 'must not persist')
        assert not _process_job(db,job.id)
        db.refresh(job)
        assert job.extracted_text is None

def test_expiry_independent_of_blob_failure(monkeypatch):
    _, engine = _client(monkeypatch)
    monkeypatch.setattr("app.ocr.worker.delete_screenshot",lambda key: None)
    from sqlalchemy.orm import Session
    deleted=[]
    monkeypatch.setattr('app.ocr.cleanup.expired_objects',lambda now: iter([]))
    def remove(key):
        if 'fail' in key: raise OSError()
        deleted.append(key)
    monkeypatch.setattr('app.ocr.cleanup.delete_screenshot',remove)
    with Session(engine) as db:
        db.add_all([OcrJob(token_hash='secret',extracted_text='private',object_key='ocr/fail.png',expires_at=utcnow()-timedelta(seconds=1)),BlobDeletion(object_key='ocr/ok.png',due_at=utcnow())]);db.commit()
        assert cleanup_expired(db)==1
        assert not db.scalars(select(OcrJob)).all()
        result=cleanup_blobs(db)
        assert result=={'blobs_removed':1,'blob_failures':1}
        assert db.get(BlobDeletion,'ocr/fail.png')
        assert cleanup_expired(db)==0
