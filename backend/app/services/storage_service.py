import hashlib
import uuid
from io import BytesIO

import boto3
from botocore.client import Config

from app.config import settings


def get_s3_client():
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        region_name=settings.s3_region,
        config=Config(signature_version="s3v4"),
    )


def compute_sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


async def upload_file(content: bytes, filename: str, content_type: str) -> tuple[str, str]:
    checksum = compute_sha256(content)
    key = f"uploads/{uuid.uuid4()}-{filename}"
    client = get_s3_client()
    client.upload_fileobj(
        BytesIO(content),
        settings.s3_bucket,
        key,
        ExtraArgs={"ContentType": content_type},
    )
    url = f"{settings.s3_endpoint}/{settings.s3_bucket}/{key}"
    return url, checksum


def parse_storage_url(url: str) -> str:
    """Extract S3 object key from stored URL."""
    prefix = f"{settings.s3_endpoint.rstrip('/')}/{settings.s3_bucket}/"
    if url.startswith(prefix):
        return url[len(prefix):]
    parts = url.split(f"/{settings.s3_bucket}/", 1)
    if len(parts) == 2:
        return parts[1]
    raise ValueError("URL de stockage invalide")


def generate_presigned_download_url(storage_url: str, expires_in: int = 3600) -> str:
    key = parse_storage_url(storage_url)
    client = get_s3_client()
    return client.generate_presigned_url(
        "get_object",
        Params={"Bucket": settings.s3_bucket, "Key": key},
        ExpiresIn=expires_in,
    )


def download_object_bytes(storage_url: str) -> bytes:
    key = parse_storage_url(storage_url)
    client = get_s3_client()
    buffer = BytesIO()
    client.download_fileobj(settings.s3_bucket, key, buffer)
    return buffer.getvalue()
