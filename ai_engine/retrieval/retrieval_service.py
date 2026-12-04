
from ai_engine.embeddings.embedding_service import generate_embedding
from backend.app.services.vector_store import (
    qdrant_client,
    ensure_collection,
)
from backend.app.core.config import settings
from qdrant_client import models


QUERY_PREFIX = (
    "Represent this sentence for searching relevant passages: "
)


def search_chunks(
    query: str,
    repository_name: str | None = None,
    top_k: int = 5,
    file_path: str | None = None,
) -> list[dict]:
    """
    Search repository chunks using semantic similarity.

    Optionally restrict results to a specific repository file.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty")

    if top_k < 1:
        raise ValueError("top_k must be at least 1")

    ensure_collection()

    query_embedding = generate_embedding(
        QUERY_PREFIX + query.strip()
    )

    conditions = []

    if repository_name:
        conditions.append(
            models.FieldCondition(
                key="repository_name",
                match=models.MatchValue(value=repository_name),
            )
        )

    if file_path:
        conditions.append(
            models.FieldCondition(
                key="file_path",
                match=models.MatchValue(value=file_path),
            )
        )

    search_filter = (
        models.Filter(must=conditions)
        if conditions
        else None
    )

    response = qdrant_client.query_points(
        collection_name=settings.QDRANT_COLLECTION,
        query=query_embedding,
        query_filter=search_filter,
        limit=top_k,
        with_payload=True,
    )

    results = []

    for point in response.points:
        payload = point.payload or {}

        results.append({
            "score": point.score,
            "repository_name": payload.get("repository_name"),
            "commit_sha": payload.get("commit_sha"),
            "file_path": payload.get("file_path"),
            "chunk_index": payload.get("chunk_index"),
            "start_line": payload.get("start_line"),
            "end_line": payload.get("end_line"),
            "content": payload.get("content"),
            "content_hash": payload.get("content_hash"),
        })

    return results
