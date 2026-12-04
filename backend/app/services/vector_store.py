
from uuid import uuid5, NAMESPACE_URL

from qdrant_client import QdrantClient, models

from backend.app.core.config import settings
from ai_engine.embeddings.embedding_service import (
    EMBEDDING_DIMENSION,
)


qdrant_client = QdrantClient(
    url=settings.QDRANT_URL
)


def ensure_collection():
    collections = qdrant_client.get_collections().collections

    collection_names = [
        collection.name for collection in collections
    ]

    if settings.QDRANT_COLLECTION not in collection_names:
        qdrant_client.create_collection(
            collection_name=settings.QDRANT_COLLECTION,
            vectors_config=models.VectorParams(
                size=EMBEDDING_DIMENSION,
                distance=models.Distance.COSINE,
            ),
        )

        print("Qdrant collection created:", settings.QDRANT_COLLECTION)


def file_has_chunks(
    repository_name: str,
    file_path: str,
) -> bool:
    """Check whether a file already has indexed chunks."""

    ensure_collection()

    result = qdrant_client.scroll(
        collection_name=settings.QDRANT_COLLECTION,
        scroll_filter=models.Filter(
            must=[
                models.FieldCondition(
                    key="repository_name",
                    match=models.MatchValue(value=repository_name),
                ),
                models.FieldCondition(
                    key="file_path",
                    match=models.MatchValue(value=file_path),
                ),
            ]
        ),
        limit=1,
        with_payload=False,
        with_vectors=False,
    )

    points, _ = result

    return len(points) > 0


def delete_file_chunks(
    repository_name: str,
    file_path: str,
):
    """Delete all chunks belonging to a file."""

    ensure_collection()

    qdrant_client.delete(
        collection_name=settings.QDRANT_COLLECTION,
        points_selector=models.FilterSelector(
            filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="repository_name",
                        match=models.MatchValue(value=repository_name),
                    ),
                    models.FieldCondition(
                        key="file_path",
                        match=models.MatchValue(value=file_path),
                    ),
                ]
            )
        ),
        wait=True,
    )


def upsert_chunks(
    repository_name: str,
    commit_sha: str,
    chunks: list[dict],
    embeddings: list[list[float]],
):
    """Insert or update chunks in Qdrant."""

    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings count must match")

    if not chunks:
        return 0

    ensure_collection()

    points = []

    for chunk, embedding in zip(chunks, embeddings):

        point_id = str(
            uuid5(
                NAMESPACE_URL,
                (
                    f"{repository_name}:"
                    f"{chunk['file_path']}:"
                    f"{chunk['chunk_index']}"
                ),
            )
        )

        payload = {
            "repository_name": repository_name,
            "commit_sha": commit_sha,
            "file_path": chunk["file_path"],
            "file_extension": chunk.get("file_extension"),
            "chunk_index": chunk["chunk_index"],
            "start_line": chunk["start_line"],
            "end_line": chunk["end_line"],
            "content": chunk["content"],
            "content_hash": chunk.get("content_hash"),
            "github_sha": chunk.get("github_sha"),
        }

        points.append(
            models.PointStruct(
                id=point_id,
                vector=embedding,
                payload=payload,
            )
        )

    qdrant_client.upsert(
        collection_name=settings.QDRANT_COLLECTION,
        points=points,
        wait=True,
    )

    return len(points)


def test_qdrant():
    return qdrant_client.get_collections()
