"""
Logging module.
Appends structured JSON entries to logs/interactions.json for every
recommendation request and feedback event.
"""
import json
from datetime import datetime
from pathlib import Path

LOG_FILE = Path(__file__).resolve().parent.parent / "logs" / "interactions.json"


def _load() -> list:
    if LOG_FILE.exists():
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []


def _save(entries: list):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, default=str)


def log_recommendation(
    query: str,
    user_profile: dict,
    retrieved_songs: list,
    ranked_results: list,
    weights: dict,
):
    entries = _load()
    entries.append({
        "type": "recommendation",
        "timestamp": datetime.now().isoformat(),
        "query": query,
        "user_profile": user_profile,
        "retrieved_count": len(retrieved_songs),
        "retrieved_titles": [s.get("title") for s in retrieved_songs],
        "weights_used": {k: round(v, 4) for k, v in weights.items()},
        "recommendations": [
            {
                "title": r["song"]["title"],
                "artist": r["song"]["artist"],
                "score": round(r["total_score"], 4),
                "feature_scores": {k: round(v, 4) for k, v in r["feature_scores"].items()},
            }
            for r in ranked_results
        ],
    })
    _save(entries)


def log_feedback(song_title: str, action: str, weights_before: dict, weights_after: dict):
    entries = _load()
    entries.append({
        "type": "feedback",
        "timestamp": datetime.now().isoformat(),
        "song": song_title,
        "action": action,
        "weights_before": {k: round(v, 4) for k, v in weights_before.items()},
        "weights_after": {k: round(v, 4) for k, v in weights_after.items()},
    })
    _save(entries)


def get_recent(n: int = 20) -> list:
    return _load()[-n:]
