"""Private Azure Blob and Queue Storage adapter; Azurite uses the same API."""

from azure.core.exceptions import ResourceExistsError
from azure.storage.blob import BlobServiceClient, ContentSettings
from azure.storage.queue import QueueServiceClient

from app.config import settings


def _connection_string() -> str:
    return settings.storage_connection_string


def _blob_service() -> BlobServiceClient:
    # Pin a version supported by both Azure Storage and current Azurite.
    return BlobServiceClient.from_connection_string(_connection_string(), api_version="2023-11-03", connection_timeout=5, read_timeout=30, retry_total=2)


def _queue_service() -> QueueServiceClient:
    return QueueServiceClient.from_connection_string(_connection_string(), api_version="2023-11-03", connection_timeout=5, read_timeout=30, retry_total=2)


def _ensure_container(client) -> None:
    try:
        client.create_container()
    except ResourceExistsError:
        pass


def _ensure_queue(client) -> None:
    try:
        client.create_queue()
    except ResourceExistsError:
        pass


def upload_screenshot(object_key: str, payload: bytes) -> None:
    container = _blob_service().get_container_client(settings.ocr_container_name)
    _ensure_container(container)
    container.upload_blob(object_key, payload, overwrite=False, content_settings=ContentSettings(content_type="image/png"))


def download_screenshot(object_key: str) -> bytes:
    return _blob_service().get_blob_client(settings.ocr_container_name, object_key).download_blob().readall()


def delete_screenshot(object_key: str) -> None:
    from azure.core.exceptions import ResourceNotFoundError

    try:
        _blob_service().get_blob_client(settings.ocr_container_name, object_key).delete_blob(delete_snapshots="include")
    except ResourceNotFoundError:
        pass


def enqueue_job(job_id: str, expires_at=None) -> None:
    queue = _queue_service().get_queue_client(settings.ocr_queue_name)
    _ensure_queue(queue)
    from app.db import utcnow
    ttl = max(1, int((expires_at - utcnow()).total_seconds())) if expires_at else 86400
    queue.send_message(job_id, time_to_live=ttl)


def get_queue_client():
    queue = _queue_service().get_queue_client(settings.ocr_queue_name)
    _ensure_queue(queue)
    return queue


def expired_objects(now):
    from datetime import timedelta
    container = _blob_service().get_container_client(settings.ocr_container_name)
    from azure.core.exceptions import ResourceNotFoundError
    try:
        for blob in container.list_blobs(name_starts_with="ocr/"):
            if blob.last_modified <= now - timedelta(hours=24):
                yield blob.name
    except ResourceNotFoundError:
        return

# Resolve at call time so explicit test/config overrides use the same backend.
from . import local_storage as _local
for _name in ('upload_screenshot', 'download_screenshot', 'delete_screenshot', 'expired_objects'):
    def _dispatch(name, azure):
        def call(*args, **kwargs):
            target = getattr(_local, name) if settings.ocr_backend == 'local-postgres' else azure
            return target(*args, **kwargs)
        return call
    globals()[_name] = _dispatch(_name, globals()[_name])
