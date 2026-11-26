"""
CPU-friendly sentence embedding loader.

The SentenceTransformer model is loaded lazily and cached in this Python process.
This prevents repeatedly loading the same model for every document or query.
"""

from functools import lru_cache
from sentence_transformers import SentenceTransformer

from app.config import settings


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    """Load the configured embedding model once, on CPU."""
    return SentenceTransformer(
        settings.EMBEDDING_MODEL,
        device="cpu",
    )


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """
    Convert text strings into normalized embedding vectors.

    Normalization makes cosine-distance retrieval more consistent.
    """
    if not texts:
        return []

    model = get_embedding_model()

    vectors = model.encode(
        texts,
        batch_size=8,
        show_progress_bar=False,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    return vectors.tolist()
