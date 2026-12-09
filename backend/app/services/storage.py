from __future__ import annotations

from uuid import uuid4

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from app.core.config import get_settings


class StorageError(RuntimeError):
    pass


def _client():
    settings = get_settings()
    if not settings.s3_access_key or not settings.s3_secret_key:
        raise StorageError("Private object storage is not configured")
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint_url,
        region_name=settings.s3_region,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
    )


def create_upload_url(user_id: str, document_type: str, mime_type: str) -> tuple[str, str]:
    settings = get_settings()
    key = f"private/kyc/{user_id}/{uuid4()}-{document_type}"
    try:
        url = _client().generate_presigned_url("put_object", Params={"Bucket": settings.s3_bucket, "Key": key, "ContentType": mime_type}, ExpiresIn=900, HttpMethod="PUT")
    except (BotoCoreError, ClientError) as exc:
        raise StorageError("Could not create private upload URL") from exc
    return key, url


def create_download_url(object_key: str) -> str:
    settings = get_settings()
    try:
        return _client().generate_presigned_url("get_object", Params={"Bucket": settings.s3_bucket, "Key": object_key}, ExpiresIn=300)
    except (BotoCoreError, ClientError) as exc:
        raise StorageError("Could not create private document URL") from exc
