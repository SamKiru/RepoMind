from minio import Minio

from backend.app.core.config import settings


minio_client = Minio(
    settings.MINIO_ENDPOINT,
    access_key=settings.MINIO_ACCESS_KEY,
    secret_key=settings.MINIO_SECRET_KEY,
    secure=settings.MINIO_SECURE,
)


def initialize_bucket():
    bucket = settings.MINIO_BUCKET

    if not minio_client.bucket_exists(bucket):
        minio_client.make_bucket(bucket)

    return bucket


def test_minio():
    return minio_client.list_buckets()
