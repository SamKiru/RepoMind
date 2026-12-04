
from pathlib import PurePosixPath


DEFAULT_CHUNK_SIZE = 80
DEFAULT_CHUNK_OVERLAP = 15


def chunk_file(
    content: str,
    file_path: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[dict]:

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between 0 and chunk_size - 1")

    lines = content.splitlines()

    if not lines:
        return []

    chunks = []
    start = 0
    chunk_index = 0

    while start < len(lines):

        end = min(start + chunk_size, len(lines))

        chunk_content = "\n".join(lines[start:end])

        if chunk_content.strip():

            chunks.append({
                "chunk_index": chunk_index,
                "file_path": file_path,
                "file_extension": PurePosixPath(file_path).suffix.lower(),
                "start_line": start + 1,
                "end_line": end,
                "content": chunk_content,
            })

            chunk_index += 1

        if end == len(lines):
            break

        start = end - overlap

    return chunks


def chunk_repository_files(
    files: list[dict],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[dict]:

    all_chunks = []

    for file in files:

        file_chunks = chunk_file(
            content=file["content"],
            file_path=file["path"],
            chunk_size=chunk_size,
            overlap=overlap,
        )

        for chunk in file_chunks:
            chunk["content_hash"] = file.get("content_hash")
            chunk["github_sha"] = file.get("github_sha")

        all_chunks.extend(file_chunks)

    return all_chunks
