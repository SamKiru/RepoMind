
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.repository_routes import router as repository_router
from backend.app.api.chat_routes import router as chat_router


app = FastAPI(
    title="RepoMind API",
    description=(
        "AI-Powered GitHub Repository Intelligence Platform "
        "using Data Engineering and RAG."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(repository_router)
app.include_router(chat_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to RepoMind API",
        "status": "running",
    }


@app.get("/health")
def health():
    return {
        "application": "RepoMind",
        "status": "healthy",
    }
