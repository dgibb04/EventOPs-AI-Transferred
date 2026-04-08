"""Cross-encoder reranker for improving RAG retrieval quality.

Fetches a larger candidate set via embedding similarity, then rescores each
(query, passage) pair with a cross-encoder model and returns the top-k results.
"""

from __future__ import annotations
from sentence_transformers import CrossEncoder
from src.config import RERANKER_MODEL

_reranker: CrossEncoder | None = None


def _get_reranker() -> CrossEncoder:
    """Lazy-load the cross-encoder model (singleton)."""
    global _reranker
    if _reranker is None:
        _reranker = CrossEncoder(RERANKER_MODEL)
    return _reranker


def rerank_results(query: str, results: list[dict], top_k: int) -> list[dict]:
    """Rerank retrieval results using a cross-encoder model.

    Args:
        query: The original search query.
        results: List of result dicts, each with at least a "content" key.
        top_k: Number of top results to return after reranking.

    Returns:
        The top_k results sorted by cross-encoder relevance score (highest first),
        each with an updated "relevance_score" field.
    """
    if not results:
        return results

    reranker = _get_reranker()
    pairs = [(query, r["content"]) for r in results]
    scores = reranker.predict(pairs)

    for result, score in zip(results, scores):
        result["relevance_score"] = round(float(score), 4)

    reranked = sorted(results, key=lambda r: r["relevance_score"], reverse=True)
    return reranked[:top_k]
