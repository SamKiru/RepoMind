
from datetime import datetime, timezone

from backend.app.core.database import SessionLocal
from backend.app.models.repository import Repository, RepositoryFile

from backend.app.services.vector_store import file_has_chunks

from ingestion.github.github_client import GitHubRepositoryClient
from ingestion.processors.file_processor import process_repository_files

from ingestion.pipelines.snapshot_storage import (
    store_file_snapshot,
    build_snapshot_object_name,
    snapshot_exists,
)

from ai_engine.retrieval.indexing_service import (
    index_repository_files,
)


def utc_now():
    return datetime.now(timezone.utc)


def sync_repository(repo_url: str):

    github = GitHubRepositoryClient()
    db = SessionLocal()

    try:
        print(f"Starting synchronization: {repo_url}")

        # 1. Fetch repository metadata
        metadata = github.get_repository(repo_url)

        repository = (
            db.query(Repository)
            .filter_by(github_id=str(metadata["id"]))
            .first()
        )

        if repository is None:

            repository = Repository(
                github_id=str(metadata["id"]),
                name=metadata["name"],
                full_name=metadata["full_name"],
                description=metadata["description"],
                url=metadata["url"],
            )

            db.add(repository)
            db.flush()

        # 2. Update repository metadata
        repository.name = metadata["name"]
        repository.full_name = metadata["full_name"]
        repository.description = metadata["description"]
        repository.url = metadata["url"]
        repository.default_branch = metadata["default_branch"]
        repository.language = metadata["language"]
        repository.stars = metadata["stars"]

        # 3. Load existing file registry
        existing_records = (
            db.query(RepositoryFile)
            .filter_by(repository_id=repository.id)
            .all()
        )

        existing_by_path = {
            record.path: record
            for record in existing_records
        }

        previous_registry = {
            record.path: {
                "content_hash": record.content_hash
            }
            for record in existing_records
            if record.status != "deleted"
        }

        # 4. Fetch files from GitHub
        github_files = github.get_repository_files(repo_url)

        # 5. Detect repository changes
        result = process_repository_files(
            github_files,
            previous_registry,
        )

        now = utc_now()

        uploaded_snapshots = 0
        skipped_snapshots = 0

        files_to_index = []

        # 6. Process current repository files
        for file in result["files"]:

            path = file["path"]
            status = file["status"]

            record = existing_by_path.get(path)

            # 7. Ensure MinIO snapshot exists
            expected_object = build_snapshot_object_name(
                metadata["full_name"],
                metadata["latest_commit_sha"],
                path,
            )

            needs_snapshot = (
                status in ("new", "modified")
                or not snapshot_exists(expected_object)
            )

            if needs_snapshot:

                object_name = store_file_snapshot(
                    metadata["full_name"],
                    metadata["latest_commit_sha"],
                    path,
                    file["content"],
                )

                uploaded_snapshots += 1

                print("Snapshot stored:", object_name)

            else:
                skipped_snapshots += 1

            # 8. Detect whether file needs vector indexing
            already_indexed = file_has_chunks(
                metadata["full_name"],
                path,
            )

            needs_indexing = (
                status in ("new", "modified")
                or not already_indexed
            )

            if needs_indexing:
                files_to_index.append(file)

            # 9. Update PostgreSQL file registry
            if record is None:

                record = RepositoryFile(
                    repository_id=repository.id,
                    path=path,
                    content_hash=file["content_hash"],
                    github_sha=file["github_sha"],
                    extension=file["extension"],
                    line_count=file["line_count"],
                    status=status,
                    version=1,
                    last_processed_at=now,
                )

                db.add(record)

            else:

                if status == "modified":
                    record.version += 1
                    record.last_processed_at = now

                elif record.status == "deleted":
                    record.version += 1
                    record.last_processed_at = now
                    status = "new"

                record.content_hash = file["content_hash"]
                record.github_sha = file["github_sha"]
                record.extension = file["extension"]
                record.line_count = file["line_count"]
                record.status = status

        # 10. Mark deleted files in PostgreSQL
        for path in result["deleted_paths"]:

            record = existing_by_path.get(path)

            if record:
                record.status = "deleted"

        # 11. Index new, modified and previously unindexed files
        indexing_result = {
            "indexed_files": 0,
            "indexed_chunks": 0,
            "deleted_files": 0,
        }

        if files_to_index or result["deleted_paths"]:

            indexing_result = index_repository_files(
                repository_name=metadata["full_name"],
                commit_sha=metadata["latest_commit_sha"],
                files=files_to_index,
                deleted_paths=result["deleted_paths"],
            )

        # 12. Update repository synchronization metadata
        repository.latest_commit_sha = metadata["latest_commit_sha"]
        repository.last_synced_at = now

        # 13. Save PostgreSQL changes
        db.commit()

        summary = result["summary"]

        print("\nSynchronization successful!")
        print("Repository:", metadata["full_name"])
        print("Latest commit:", metadata["latest_commit_sha"])

        print("\nFile change summary:", summary)

        print("\nMinIO:")
        print("Snapshots uploaded:", uploaded_snapshots)
        print("Snapshots skipped:", skipped_snapshots)

        print("\nQdrant:")
        print("Files indexed:", indexing_result["indexed_files"])
        print("Chunks indexed:", indexing_result["indexed_chunks"])
        print("Deleted files:", indexing_result["deleted_files"])

        return {
            "repository": metadata["full_name"],
            "latest_commit_sha": metadata["latest_commit_sha"],
            "summary": summary,
            "snapshots_uploaded": uploaded_snapshots,
            "snapshots_skipped": skipped_snapshots,
            "indexing": indexing_result,
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
        github.close()


if __name__ == "__main__":

    sync_repository(
        "https://github.com/octocat/Hello-World"
    )
