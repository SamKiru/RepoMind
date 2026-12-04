
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ai_engine.retrieval.rag_service import (
    answer_repository_question,
)


router = APIRouter(
    prefix="/chat",
    tags=["AI Repository Chat"],
)


class ChatRequest(BaseModel):
    repository_name: str = Field(
        min_length=1,
        description="GitHub repository name, e.g. octocat/Hello-World",
    )

    question: str = Field(
        min_length=1,
        description="Question about the repository",
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Number of relevant chunks to retrieve",
    )


@router.post("/ask")
def ask_repository(request: ChatRequest):
    """
    Ask natural-language questions about
    an indexed GitHub repository using RAG.
    """

    try:
        result = answer_repository_question(
            question=request.question,
            repository_name=request.repository_name,
            top_k=request.top_k,
        )

        return {
            "status": "success",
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
            detail=f"Repository question failed: {exc}",
        ) from exc
