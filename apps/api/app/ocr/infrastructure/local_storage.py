"""Private local files. Caller serializes uploads with the PostgreSQL upload lock."""
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile
from datetime import timedelta
from app.config import settings

KEY = re.compile(r'ocr/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\.png\Z')

def root():
    directory = Path(settings.ocr_local_dir)
    if directory.is_symlink():
        raise ValueError('INVALID_STORAGE')
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    return directory

def path_for(key):
    if not KEY.fullmatch(key):
        raise ValueError('INVALID_OBJECT_KEY')
    path = root() / key.removeprefix('ocr/')
    if path.is_symlink():
        raise ValueError('INVALID_OBJECT_KEY')
    return path

def upload_screenshot(key, payload):
    path = path_for(key)
    if path.exists():
        raise FileExistsError('OBJECT_EXISTS')
    directory = root()
    used = sum(p.lstat().st_size for p in directory.iterdir() if p.is_file() and not p.is_symlink())
    if used + len(payload) > settings.ocr_max_storage_bytes or shutil.disk_usage(directory).free - len(payload) < settings.ocr_min_free_bytes:
        raise OSError('STORAGE_CAPACITY')
    fd, name = tempfile.mkstemp(prefix='.upload-', suffix='.tmp', dir=directory)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)

def download_screenshot(key):
    path = path_for(key)
    fd = os.open(path, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
    with os.fdopen(fd, 'rb') as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError('INVALID_OBJECT_KEY')
        return stream.read(settings.max_upload_bytes + 1)

def delete_screenshot(key):
    path_for(key).unlink(missing_ok=True)

def expired_objects(now):
    # Do not delete files belonging to a still-active job.
    from sqlalchemy import select
    from app.db import SessionLocal
    from .models import OcrJob
    cutoff = (now - timedelta(hours=24)).timestamp()
    with SessionLocal() as db:
        active = set(db.scalars(select(OcrJob.object_key).where(OcrJob.expires_at > now)))
    for path in root().iterdir():
        if path.is_symlink() or not path.is_file() or path.stat().st_mtime > cutoff:
            continue
        key = 'ocr/' + path.name
        if KEY.fullmatch(key) and key not in active:
            yield key
        elif re.fullmatch(r'\.upload-[\w-]+\.tmp', path.name):
            path.unlink(missing_ok=True)
