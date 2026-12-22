"""Only opaque, server-selected names in a private S3 bucket."""

import hashlib
from contextlib import closing
from pathlib import Path
from time import sleep
from uuid import UUID

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from app.config import WorkerSettings

BUCKET = "teacher-materials"
STORAGE_ERRORS = (BotoCoreError, ClientError, OSError)


def client(config):
    return boto3.client(
        "s3",
        endpoint_url=config.object_endpoint,
        region_name="us-east-1",
        aws_access_key_id=config.object_access_key,
        aws_secret_access_key=config.object_secret.get_secret_value(),
        config=Config(
            connect_timeout=3,
            read_timeout=6,
            retries={"total_max_attempts": 2},
            s3={"addressing_style": "path"},
        ),
    )


def key(owner: UUID, source: UUID) -> str:
    return f"private/{owner.hex}/{source.hex}"


def put(config, owner, source, stream, size):
    client(config).put_object(
        Bucket=BUCKET,
        Key=key(owner, source),
        Body=stream,
        ContentLength=size,
        ContentType="application/octet-stream",
        IfNoneMatch="*",
    )


def download(config, owner, source, path: Path, size: int, checksum: str):
    obj = client(config).get_object(Bucket=BUCKET, Key=key(owner, source))
    digest = hashlib.sha256()
    with closing(obj["Body"]) as body, path.open("wb") as out:
        if obj["ContentLength"] != size or size > config.upload_max_bytes:
            raise OSError("size mismatch")
        received = 0
        for chunk in body.iter_chunks(65536):
            received += len(chunk)
            if received > size:
                raise OSError("size mismatch")
            digest.update(chunk)
            out.write(chunk)
    if digest.hexdigest() != checksum:
        raise OSError("checksum mismatch")


def remove(config, owner, source):
    client(config).delete_object(Bucket=BUCKET, Key=key(owner, source))


def frame(config, owner, preview_id, entry):
    start, length, checksum = entry
    if not 0 < length <= 4 * 1024**2 or start < 4:
        raise OSError("Invalid preview")
    obj = client(config).get_object(
        Bucket=BUCKET, Key=key(owner, preview_id), Range=f"bytes={start}-{start + length - 1}"
    )
    with closing(obj["Body"]) as body:
        data = body.read(length + 1)
    if len(data) != length or hashlib.sha256(data).hexdigest() != checksum:
        raise OSError("Invalid preview")
    return data


def initialize():
    s3 = client(WorkerSettings())
    for i in range(20):
        try:
            try:
                s3.head_bucket(Bucket=BUCKET)
            except ClientError as exc:
                if exc.response["ResponseMetadata"]["HTTPStatusCode"] != 404:
                    raise
                s3.create_bucket(Bucket=BUCKET)
            return
        except STORAGE_ERRORS:
            if i == 19:
                raise RuntimeError("Private storage unavailable") from None
            sleep(2)


if __name__ == "__main__":
    initialize()
