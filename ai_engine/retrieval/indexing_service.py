
from ai_engine.retrieval.chunker import chunk_file
from ai_engine.embeddings.embedding_service import generate_embeddings
from backend.app.services.vector_store import (
    ensure_collection,
    delete_file_chunks,
    upsert_chunks,
)


def index_repository_files(
    repository_name: str,
    commit_sha: str,
    files: list[dict],
    deleted_paths: list[str] | None = None,
):
    """
    Chunk repository files, generate embeddings,
    and store them in Qdrant.
    """

    ensure_collection()

    indexed_files = 0
    indexed_chunks = 0
    deleted_files = 0

    deleted_paths = deleted_paths or []

    # 1. Remove chunks belonging to deleted files.
    for file_path in deleted_paths:

        delete_file_chunks(
            repository_name,
            file_path,
        )

        deleted_files += 1

        print("Removed deleted file from Qdrant:", file_path)

    # 2. Process each current repository file.
    for file in files:

        file_path = file["path"]

        # 3. Split file into chunks.
        chunks = chunk_file(
            content=file["content"],
            file_path=file_path,
        )

        # Attach file metadata to every chunk.
        for chunk in chunks:
            chunk["content_hash"] = file.get("content_hash")
            chunk["github_sha"] = file.get("github_sha")

        # 4. Generate embeddings.
        texts = [
            chunk["content"]
            for chunk in chunks
        ]

        embeddings = generate_embeddings(texts)

        # 5. Replace existing chunks for this file.
        delete_file_chunks(
            repository_name,
            file_path,
        )

        # 6. Store new chunks in Qdrant.
        stored_count = upsert_chunks(
            repository_name=repository_name,
            commit_sha=commit_sha,
            chunks=chunks,
            embeddings=embeddings,
        )

        indexed_files += 1
        indexed_chunks += stored_count

        print(
            f"Indexed: {file_path} "
            f"({stored_count} chunks)"
        )

    result = {
        "repository": repository_name,
        "indexed_files": indexed_files,
        "indexed_chunks": indexed_chunks,
        "deleted_files": deleted_files,
    }

    print("\nIndexing completed!")
    print("Result:", result)

    return result
