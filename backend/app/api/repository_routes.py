
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, HttpUrl
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.repository import Repository
from ingestion.pipelines.sync_pipeline import sync_repository


router = APIRouter(
    prefix="/repositories",
    tags=["Repositories"],
)


class RepositorySyncRequest(BaseModel):
    repo_url: HttpUrl


@router.post("/sync")
def synchronize_repository(request: RepositorySyncRequest):
    """
    Synchronize a GitHub repository.

    Fetch files, detect changes, store snapshots,
    update PostgreSQL and index content in Qdrant.
    """

    try:
        result = sync_repository(str(request.repo_url))

        return {
            "status": "success",
            "message": "Repository synchronized successfully",
            "data": result,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Repository synchronization failed: {exc}",
        ) from exc


@router.get("")
def list_repositories(db: Session = Depends(get_db)):
    """
    Retrieve all repositories registered in PostgreSQL.
    """

    try:
        repositories = (
            db.query(Repository)
            .order_by(
                Repository.last_synced_at.desc().nullslast(),
                Repository.created_at.desc(),
            )
            .all()
        )

        return {
            "status": "success",
            "count": len(repositories),
            "repositories": [
                {
                    "id": repository.id,
                    "github_id": repository.github_id,
                    "name": repository.name,
                    "full_name": repository.full_name,
                    "description": repository.description,
                    "url": repository.url,
                    "default_branch": repository.default_branch,
                    "language": repository.language,
                    "stars": repository.stars,
                    "latest_commit_sha": repository.latest_commit_sha,
                    "last_synced_at": repository.last_synced_at,
                    "created_at": repository.created_at,
                }
                for repository in repositories
            ],
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve repositories: {exc}",
        ) from exc
