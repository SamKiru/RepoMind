import hashlib
from pathlib import PurePosixPath


SUPPORTED_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx",
    ".java", ".c", ".cpp", ".h", ".cs",
    ".go", ".rs", ".php", ".rb",
    ".html", ".css", ".sql",
    ".md", ".txt", ".rst",
    ".json", ".yaml", ".yml", ".toml",
    ".xml", ".sh", ".ps1",
}

SUPPORTED_FILENAMES = {
    "README", "README.md",
    "LICENSE", "LICENSE.md",
    "Dockerfile", "Makefile",
    "requirements.txt",
    ".gitignore",
}


def is_supported_file(path: str) -> bool:
    filename = PurePosixPath(path).name

    if filename in SUPPORTED_FILENAMES:
        return True

    return PurePosixPath(path).suffix.lower() in SUPPORTED_EXTENSIONS


def calculate_hash(content: str) -> str:
    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()


def process_repository_files(
    files: list,
    previous_registry: dict | None = None,
) -> dict:

    previous_registry = previous_registry or {}

    processed = []
    current_paths = set()

    for file in files:
        path = file["path"]
        content = file["content"]

        if not is_supported_file(path):
            continue

        if "\x00" in content:
            continue

        content_hash = calculate_hash(content)
        current_paths.add(path)

        previous = previous_registry.get(path)

        if previous is None:
            status = "new"
        elif previous.get("content_hash") == content_hash:
            status = "unchanged"
        else:
            status = "modified"

        processed.append({
            "path": path,
            "content": content,
            "github_sha": file.get("sha"),
            "content_hash": content_hash,
            "extension": PurePosixPath(path).suffix.lower(),
            "line_count": len(content.splitlines()),
            "status": status,
        })

    deleted_paths = set(previous_registry.keys()) - current_paths

    return {
        "files": processed,
        "summary": {
            "new": sum(f["status"] == "new" for f in processed),
            "modified": sum(f["status"] == "modified" for f in processed),
            "unchanged": sum(f["status"] == "unchanged" for f in processed),
            "deleted": len(deleted_paths),
            "total_processed": len(processed),
        },
        "deleted_paths": sorted(deleted_paths),
    }
