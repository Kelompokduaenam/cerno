"""Sanitized operational logs; no exception payloads or SDK diagnostics."""
import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

def configure(name):
    directory = Path(__file__).resolve().parents[3] / '.local' / 'logs'
    directory.mkdir(parents=True, exist_ok=True)
    import time
    for old in directory.glob(name + '.log.*'):
        if old.is_file() and old.stat().st_mtime < time.time() - 14 * 86400:
            old.unlink()
    handler = TimedRotatingFileHandler(directory / (name + '.log'), when='midnight', backupCount=14, encoding='utf8', utc=True)
    handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(message)s'))
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(handler)
    logging.getLogger('azure').setLevel(logging.CRITICAL)
    return logging.getLogger(name)
