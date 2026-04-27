"""Ranker module — sorts scored songs and returns the top-k."""


def rank(scored_songs: list, k: int = 5) -> list:
    """Return top-k scored songs sorted by total_score descending."""
    return sorted(scored_songs, key=lambda x: x["total_score"], reverse=True)[:k]
