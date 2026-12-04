
import re

from ai_engine.retrieval.retrieval_service import search_chunks
from ai_engine.llm.llm_service import generate_answer


def extract_file_path(question: str) -> str | None:
    """
    Extract a repository file path explicitly mentioned
    in the user's question.
    """

    pattern = (
        r'(?<![\w/-])'
        r'((?:[\w.-]+/)+[\w-]+\.[A-Za-z0-9]+)'
        r'(?![\w/-])'
    )

    match = re.search(pattern, question)

    return match.group(1) if match else None


def build_numbered_context(chunks: list[dict]) -> str:
    """
    Build source context with absolute line numbers.
    Remove duplicate lines caused by overlapping chunks.
    """

    file_lines = {}

    for chunk in chunks:
        file_path = chunk.get("file_path", "Unknown")
        start_line = chunk.get("start_line")

        if start_line is None:
            continue

        lines = chunk.get("content", "").splitlines()

        if file_path not in file_lines:
            file_lines[file_path] = {}

        for offset, line in enumerate(lines):
            absolute_line = start_line + offset

            # Preserve the first occurrence of each source line.
            file_lines[file_path].setdefault(
                absolute_line,
                line,
            )

    context_parts = []

    for file_path, numbered_lines in file_lines.items():

        sorted_lines = sorted(numbered_lines.items())

        if not sorted_lines:
            continue

        context_parts.append(
            f"Source: {file_path}\n"
            "Content with absolute source line numbers:\n"
            + "\n".join(
                f"[{line_number}] {line}"
                for line_number, line in sorted_lines
            )
        )

    return "\n\n".join(context_parts)


def answer_repository_question(
    question: str,
    repository_name: str,
    top_k: int = 5,
) -> dict:
    """
    Retrieve repository chunks and generate
    an answer grounded in numbered source context.
    """

    # 1. Detect an explicitly requested source file.
    requested_file = extract_file_path(question)

    # 2. Retrieve relevant chunks.
    chunks = search_chunks(
        query=question,
        repository_name=repository_name,
        top_k=top_k,
        file_path=requested_file,
    )

    # 3. Fall back to semantic retrieval if necessary.
    if not chunks and requested_file:
        chunks = search_chunks(
            query=question,
            repository_name=repository_name,
            top_k=top_k,
        )

    if not chunks:
        return {
            "repository": repository_name,
            "question": question,
            "answer": (
                "I couldn't find relevant information in "
                "this repository to answer your question."
            ),
            "sources": [],
        }

    # 4. Sort chunks into source-code order.
    chunks.sort(
        key=lambda chunk: (
            chunk.get("file_path") or "",
            chunk.get("start_line") or 0,
        )
    )

    # 5. Build explicitly numbered source context.
    context = build_numbered_context(chunks)

    # 6. Build source metadata for API response.
    sources = []

    for chunk in chunks:
        sources.append({
            "file_path": chunk.get("file_path"),
            "start_line": chunk.get("start_line"),
            "end_line": chunk.get("end_line"),
            "commit_sha": chunk.get("commit_sha"),
            "relevance_score": round(
                chunk.get("score", 0), 4
            ),
        })

    # 7. Generate the repository-grounded answer.
    answer = generate_answer(
        question=question,
        context=context,
    )

    return {
        "repository": repository_name,
        "question": question,
        "answer": answer,
        "sources": sources,
    }
