"""
Scoring module.
Scores each song against the user profile using weighted feature matching.
Weights are dynamic and provided by the feedback handler.

Base weights (per project spec): genre=0.40, mood=0.20, energy=0.20, acousticness=0.20
"""
import math

DEFAULT_WEIGHTS = {
    "genre": 0.40,
    "mood": 0.20,
    "energy": 0.20,
    "acousticness": 0.20,
}
SIGMA = 0.2  # Gaussian standard deviation for continuous features


def _gaussian(diff: float) -> float:
    return math.exp(-(diff ** 2) / (2 * SIGMA ** 2))


def score_song(song: dict, user_profile: dict, weights: dict) -> tuple:
    """
    Score a single song against the user profile.
    Returns (total_score: float, feature_scores: dict, reasons: list[str]).
    """
    feature_scores = {}
    reasons = []

    # --- Genre (binary) ---
    user_genre = (user_profile.get("genre") or "").strip().lower()
    song_genre = song.get("genre", "").lower()
    if user_genre and user_genre != "any":
        g = 1.0 if song_genre == user_genre else 0.0
        reasons.append(f"Genre {'✓' if g else '✗'} ({song_genre} vs {user_genre}) → {g:.2f}")
    else:
        g = 0.5  # neutral when no preference
        reasons.append(f"Genre: {song_genre} (no preference) → 0.50")
    feature_scores["genre"] = g

    # --- Mood (binary) ---
    user_mood = (user_profile.get("mood") or "").strip().lower()
    song_mood = song.get("mood", "").lower()
    if user_mood and user_mood != "any":
        m = 1.0 if song_mood == user_mood else 0.0
        reasons.append(f"Mood {'✓' if m else '✗'} ({song_mood} vs {user_mood}) → {m:.2f}")
    else:
        m = 0.5
        reasons.append(f"Mood: {song_mood} (no preference) → 0.50")
    feature_scores["mood"] = m

    # --- Energy (Gaussian) ---
    target_e = float(user_profile.get("energy", 0.5))
    song_e = float(song.get("energy", 0.5))
    e = _gaussian(abs(song_e - target_e))
    reasons.append(f"Energy {song_e:.2f} vs target {target_e:.2f} → {e:.2f}")
    feature_scores["energy"] = e

    # --- Acousticness (Gaussian) ---
    likes_acoustic = bool(user_profile.get("likes_acoustic", False))
    acoustic_target = 1.0 if likes_acoustic else 0.0
    song_a = float(song.get("acousticness", 0.5))
    a = _gaussian(abs(song_a - acoustic_target))
    reasons.append(f"Acousticness {song_a:.2f} vs target {acoustic_target:.2f} → {a:.2f}")
    feature_scores["acousticness"] = a

    # --- Weighted total (weights already sum to 1.0) ---
    total = sum(weights[k] * feature_scores[k] for k in weights)
    reasons.append(f"Total: {total:.3f}")

    return total, feature_scores, reasons


def score_songs(songs: list, user_profile: dict, weights: dict) -> list:
    """Score all songs; return list of dicts with song, total_score, feature_scores, reasons."""
    results = []
    for song in songs:
        total, feature_scores, reasons = score_song(song, user_profile, weights)
        results.append({
            "song": song,
            "total_score": total,
            "feature_scores": feature_scores,
            "reasons": reasons,
        })
    return results
