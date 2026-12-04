
from io import BytesIO

from minio.error import S3Error

from backend.app.services.object_storage import (
    minio_client,
    initialize_bucket,
)
from backend.app.core.config import settings


def build_snapshot_object_name(
    repository_name: str,
    commit_sha: str,
    file_path: str,
) -> str:
    return (
        f"repositories/{repository_name}/"
        f"{commit_sha}/{file_path}"
    )


def snapshot_exists(object_name: str) -> bool:
    initialize_bucket()

    try:
        minio_client.stat_object(
            settings.MINIO_BUCKET,
            object_name,
        )
        return True

    except S3Error as exc:
        if exc.code in ("NoSuchKey", "NoSuchObject", "NotFound"):
            return False

        raise


def store_file_snapshot(
    repository_name: str,
    commit_sha: str,
    file_path: str,
    content: str,
):
    initialize_bucket()

    object_name = build_snapshot_object_name(
        repository_name,
        commit_sha,
        file_path,
    )

    file_bytes = content.encode("utf-8")

    minio_client.put_object(
        bucket_name=settings.MINIO_BUCKET,
        object_name=object_name,
        data=BytesIO(file_bytes),
        length=len(file_bytes),
        content_type="text/plain; charset=utf-8",
    )

    return object_name


def list_repository_snapshots(repository_name: str):
    initialize_bucket()

    prefix = f"repositories/{repository_name}/"

    objects = minio_client.list_objects(
        settings.MINIO_BUCKET,
        prefix=prefix,
        recursive=True,
    )

    return [obj.object_name for obj in objects]
