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
