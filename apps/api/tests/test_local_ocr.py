import os
from datetime import timedelta
from uuid import uuid4
from pathlib import Path
import pytest
from sqlalchemy import select
from app.config import settings
from app.db import SessionLocal, engine, utcnow
from app.ocr.infrastructure import local_storage as store
from app.ocr.infrastructure.models import OcrJob
from app.ocr import worker

def test_local_upload_poll_review_and_cleanup(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from app.db import get_db
    from app.ocr.api import router
    from app.ocr.application import validate_ocr_review
    from app.ocr.cleanup import cleanup_expired, cleanup_blobs
    from app.ocr.infrastructure.models import BlobDeletion
    from PIL import Image
    from io import BytesIO
    assert engine.url.database.endswith('_test')
    monkeypatch.setattr(settings, 'ocr_backend', 'local-postgres')
    monkeypatch.setattr(settings, 'ocr_local_dir', str(tmp_path))
    monkeypatch.setattr(settings, 'ocr_min_free_bytes', 0)
    monkeypatch.setattr(worker, 'extract_text', lambda _: 'teks awal')
    app = FastAPI(); app.include_router(router)
    def database():
        with SessionLocal() as db: yield db
    app.dependency_overrides[get_db] = database
    client = TestClient(app)
    output=BytesIO(); Image.new('RGB',(128,128),'white').save(output,format='PNG')
    created=client.post('/api/v1/ocr-jobs',files={'screenshot':('sample.png',output.getvalue(),'image/png')})
    assert created.status_code == 202
    body=created.json()
    try:
        assert client.get(body['status_url']).status_code == 404
        assert worker.run_worker_once()
        polled=client.get(body['status_url'],headers={'X-Access-Token':body['access_token']})
        assert polled.json()['extracted_text']=='teks awal'
        with SessionLocal() as db:
            _, reviewed=validate_ocr_review(db,body['id'],body['access_token'],'teks koreksi')
            assert reviewed=='teks koreksi'
            job=db.get(OcrJob,body['id']); key=job.object_key
            assert not store.path_for(key).exists()
            job.expires_at=utcnow()-timedelta(seconds=1); db.commit()
            cleanup_expired(db); cleanup_blobs(db)
            assert db.get(OcrJob,body['id']) is None
        monkeypatch.setattr(settings, 'ocr_max_storage_bytes', 0)
        refused=client.post('/api/v1/ocr-jobs',files={'screenshot':('sample.png',output.getvalue(),'image/png')})
        assert refused.status_code==503
    finally:
        with SessionLocal() as db:
            job = db.get(OcrJob, body['id'])
            if job:
                marker = db.get(BlobDeletion, job.object_key)
                if marker: db.delete(marker)
                db.delete(job)
            db.commit()

def test_local_files_and_capacity(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, 'ocr_local_dir', str(tmp_path))
    monkeypatch.setattr(settings, 'ocr_min_free_bytes', 0)
    key = f'ocr/{uuid4()}.png'
    store.upload_screenshot(key, b'png')
    assert store.download_screenshot(key) == b'png'
    with pytest.raises(ValueError): store.download_screenshot('ocr/../../secret')
    if os.name != 'nt':
        link = tmp_path / f'{uuid4()}.png'
        link.symlink_to(tmp_path / key[4:])
        with pytest.raises(ValueError): store.download_screenshot('ocr/' + link.name)
        link.unlink()
    monkeypatch.setattr(settings, 'ocr_max_storage_bytes', 3)
    with pytest.raises(OSError): store.upload_screenshot(f'ocr/{uuid4()}.png', b'x')
    store.delete_screenshot(key)
    store.delete_screenshot(key)

def test_postgres_claim_recovery_and_real_ocr(tmp_path, monkeypatch):
    assert engine.url.database.endswith('_test'), 'Disposable database required'
    monkeypatch.setattr(settings, 'ocr_backend', 'local-postgres')
    monkeypatch.setattr(settings, 'ocr_local_dir', str(tmp_path))
    monkeypatch.setattr(settings, 'ocr_min_free_bytes', 0)
    monkeypatch.setattr(worker, 'download_screenshot', store.download_screenshot)
    monkeypatch.setattr(worker, 'delete_screenshot', store.delete_screenshot)
    jobs = []
    with SessionLocal() as db:
        for ready in (None, utcnow(), utcnow()):
            job = OcrJob(id=str(uuid4()), token_hash='synthetic', object_key=f'ocr/{uuid4()}.png', enqueued_at=ready)
            jobs.append(job.id); db.add(job)
        db.commit()
    original = worker.extract_text
    monkeypatch.setattr(worker, 'extract_text', lambda _: 'teks sintetis')
    try:
        for job_id in jobs:
            with SessionLocal() as db:
                store.upload_screenshot(db.get(OcrJob, job_id).object_key, b'image')
        with SessionLocal() as locked:
            first = locked.scalar(select(OcrJob).where(OcrJob.id == jobs[1]).with_for_update())
            assert worker.run_worker_once()
            with SessionLocal() as db:
                assert db.get(OcrJob, jobs[2]).status == 'completed'
                assert db.get(OcrJob, jobs[0]).attempts == 0
                assert db.get(OcrJob, jobs[1]).attempts == 0
            locked.rollback()
        with SessionLocal() as db:
            job = db.get(OcrJob, jobs[1]); job.status='processing'
            job.lease_until=utcnow()-timedelta(seconds=1); db.commit()
        assert worker.run_worker_once()
        with SessionLocal() as db:
            assert db.get(OcrJob, jobs[1]).status == 'completed'
        # One real synthetic Indonesian image, no classifier/dataset evaluation.
        from PIL import Image, ImageDraw, ImageFont
        image = Image.new('RGB', (1600, 250), 'white')
        font_path = 'C:/Windows/Fonts/arial.ttf' if os.name == 'nt' else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
        ImageDraw.Draw(image).text((30, 45), 'Halo, besok kita belajar bersama di kampus.', fill='black', font=ImageFont.truetype(font_path, 42))
        from io import BytesIO
        output=BytesIO(); image.save(output, format='PNG')
        monkeypatch.setattr(settings, 'tesseract_cmd', 'C:/Program Files/Tesseract-OCR/tesseract.exe' if os.name == 'nt' else 'tesseract')
        text = original(output.getvalue())
        assert 'kampus' in text.lower() and 'besok' in text.lower()
    finally:
        with SessionLocal() as db:
            for job_id in jobs:
                job=db.get(OcrJob,job_id)
                if job: db.delete(job)
            db.commit()
