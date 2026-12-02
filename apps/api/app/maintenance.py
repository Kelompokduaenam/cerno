"""Run periodically with `python -m app.maintenance`."""

from sqlalchemy import delete, select, text
from app.db import engine

from app.analysis.models import Analysis, HistoryItem
from app.auth.models import LoginSession
from app.community.service import cleanup_expired as cleanup_community, delete_feedback_for_analysis
from app.db import SessionLocal, utcnow
from app.ocr.cleanup import cleanup_expired as cleanup_ocr, cleanup_blobs


def _database_cleanup() -> dict[str, int]:
    result = {}
    with SessionLocal() as db:
        for model, label in [(LoginSession, "sessions"), (HistoryItem, "history"), (Analysis, "analyses")]:
            count = 0
            try:
                while True:
                    rows = db.scalars(select(model).where(model.expires_at <= utcnow()).limit(100)).all()
                    if not rows:
                        break
                    for row in rows:
                        if model is HistoryItem and row.analysis_id:
                            delete_feedback_for_analysis(db, row.analysis_id, owner_id=row.user_id)
                        db.delete(row)
                    db.commit()
                    count += len(rows)
                result[label + "_removed"] = count
            except Exception:
                db.rollback()
                result[label + "_failures"] = 1
        for label, operation in [("community", cleanup_community), ("ocr_jobs", cleanup_ocr), ("blobs", cleanup_blobs)]:
            try:
                value = operation(db)
                result.update(value if isinstance(value, dict) else {label + "_removed": value})
            except Exception:
                db.rollback()
                result[label + "_failures"] = 1
    return result


def run_cleanup() -> dict[str, int]:
    # Session-level lock stays held across the independent cleanup transactions.
    with engine.connect() as lock:
        if not lock.scalar(text("SELECT pg_try_advisory_lock(73490216)")):
            return {"skipped_overlap": 1}
        try:
            return _database_cleanup()
        finally:
            lock.execute(text("SELECT pg_advisory_unlock(73490216)"))


if __name__ == "__main__":
    import json
    import time
    from app.operations import configure
    logger = configure("cleanup")
    started = time.monotonic()
    try:
        result = run_cleanup()
    except Exception:
        result = {"dependency_failures": 1}
    result["duration_seconds"] = round(time.monotonic() - started, 2)
    summary = json.dumps(result)
    logger.info(summary)
    print(summary)
    raise SystemExit(1 if any(v for k, v in result.items() if k.endswith("failures")) else 0)
