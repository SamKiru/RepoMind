import re
from github import Github
from github.GithubException import GithubException

from backend.app.core.config import settings


class GitHubRepositoryClient:

    def __init__(self):
        self.client = Github(settings.GITHUB_TOKEN or None)

    @staticmethod
    def parse_repository_url(repo_url: str):
        pattern = r"github\.com/([^/]+)/([^/#?]+)"
        match = re.search(pattern, repo_url.strip())

        if not match:
            raise ValueError("Invalid GitHub repository URL")

        owner = match.group(1)
        repo_name = match.group(2).removesuffix(".git")

        return owner, repo_name

    def get_repository(self, repo_url: str):
        owner, repo_name = self.parse_repository_url(repo_url)

        try:
            repo = self.client.get_repo(f"{owner}/{repo_name}")

            return {
                "id": repo.id,
                "name": repo.name,
                "full_name": repo.full_name,
                "description": repo.description,
                "url": repo.html_url,
                "default_branch": repo.default_branch,
                "stars": repo.stargazers_count,
                "language": repo.language,
                "updated_at": repo.updated_at.isoformat() if repo.updated_at else None,
                "latest_commit_sha": repo.get_branch(
                    repo.default_branch
                ).commit.sha,
            }

        except GithubException as exc:
            raise RuntimeError(
                f"GitHub API error ({exc.status}): {exc.data}"
            ) from exc

    def get_repository_files(self, repo_url: str):
        owner, repo_name = self.parse_repository_url(repo_url)
        repo = self.client.get_repo(f"{owner}/{repo_name}")

        files = []

        contents = repo.get_contents("")

        while contents:
            item = contents.pop(0)

            if item.type == "dir":
                contents.extend(repo.get_contents(item.path))

            elif item.type == "file":
                if item.size > 1_000_000:
                    continue

                try:
                    content = item.decoded_content.decode(
                        "utf-8", errors="replace"
                    )

                    files.append({
                        "path": item.path,
                        "content": content,
                        "sha": item.sha,
                        "size": item.size,
                    })

                except Exception:
                    continue

        return files

    def close(self):
        self.client.close()
