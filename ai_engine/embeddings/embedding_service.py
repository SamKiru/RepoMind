
import truststore

# Use Windows trusted certificates for HTTPS verification.
truststore.inject_into_ssl()

from fastembed import TextEmbedding


MODEL_NAME = "BAAI/bge-small-en-v1.5"
EMBEDDING_DIMENSION = 384

_embedding_model = None


def get_embedding_model():
    global _embedding_model

    if _embedding_model is None:
        print(f"Loading embedding model: {MODEL_NAME}")

        _embedding_model = TextEmbedding(
            model_name=MODEL_NAME
        )

    return _embedding_model


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    model = get_embedding_model()

    embeddings = model.embed(texts)

    return [
        embedding.tolist()
        for embedding in embeddings
    ]


def generate_embedding(text: str) -> list[float]:
    embeddings = generate_embeddings([text])
    return embeddings[0]


def get_embedding_dimension() -> int:
    return EMBEDDING_DIMENSION
