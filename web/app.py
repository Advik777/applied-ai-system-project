import sys
from pathlib import Path

# Make src/ importable when running from project root or from web/
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from flask import Flask, jsonify, render_template, request

from src import logger as app_logger
from src import llm
from src.feedback import FeedbackHandler
from src.guardrails import validate_input, validate_llm_output
from src.ranker import rank
from src.retriever import Retriever, load_songs
from src.scorer import DEFAULT_WEIGHTS, score_songs

app = Flask(__name__, template_folder="templates", static_folder="static")

# --- Global state (in-memory, resets on server restart) ---
_songs = load_songs()
_retriever = Retriever(_songs)
_feedback = FeedbackHandler()
# Maps song_id → {song, feature_scores} for the most recent recommendation batch
_last_recs: dict = {}


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/recommend", methods=["POST"])
def recommend():
    data = request.get_json(force=True)

    vibe_text: str = (data.get("vibe_text") or "").strip()
    genre: str = data.get("genre", "any")
    mood: str = data.get("mood", "any")
    energy: float = float(data.get("energy", 0.5))
    likes_acoustic: bool = bool(data.get("likes_acoustic", False))
    energy_touched: bool = bool(data.get("energy_touched", False))
    acoustic_touched: bool = bool(data.get("acoustic_touched", False))

    # Guardrail 1 — validate user input before it reaches the LLM
    if vibe_text:
        ok, reason = validate_input(vibe_text)
        if not ok:
            return jsonify({"error": reason}), 400

    # Step 1 — LLM query understanding
    llm_extraction: dict = {}
    if vibe_text:
        try:
            llm_extraction = llm.understand_query(vibe_text)
        except Exception as exc:
            print(f"[/recommend] LLM understand_query error: {exc}")

    # Guardrail 2 — validate and sanitize LLM structured output
    if llm_extraction:
        llm_extraction, gr_warning = validate_llm_output(llm_extraction)
        if gr_warning != "OK":
            print(f"[guardrails] LLM output sanitized: {gr_warning}")

    # Step 2 — Build user profile (explicit form inputs override LLM suggestions)
    user_profile = {
        "vibe_text": vibe_text,
        "genre": genre if genre != "any" else (llm_extraction.get("suggested_genre") or "any"),
        "mood": mood if mood != "any" else (llm_extraction.get("suggested_mood") or "any"),
        "energy": energy if energy_touched else float(llm_extraction.get("suggested_energy") or energy),
        "likes_acoustic": likes_acoustic if acoustic_touched else bool(
            llm_extraction.get("suggested_acoustic") if llm_extraction.get("suggested_acoustic") is not None
            else likes_acoustic
        ),
    }

    # Step 3 — Build retrieval query
    search_q = llm_extraction.get("search_query") or vibe_text
    if not search_q:
        parts = [p for p in [user_profile["genre"], user_profile["mood"]] if p != "any"]
        search_q = " ".join(parts) or "music"
    # Augment with explicit genre/mood so TF-IDF has more signal
    full_query = f"{search_q} {user_profile['genre']} {user_profile['mood']}".replace("any", "").strip()

    # Step 4 — Retrieve (RAG)
    retrieved_songs, retrieval_scores = _retriever.retrieve(full_query, k=10)

    # Step 5 — Score
    current_weights = _feedback.get_weights()
    scored = score_songs(retrieved_songs, user_profile, current_weights)

    # Step 6 — Rank
    top5 = rank(scored, k=5)

    # Step 7 — Generate explanations
    explanations: list = []
    try:
        explanations = llm.generate_explanations(user_profile, top5)
    except Exception as exc:
        print(f"[/recommend] LLM generate_explanations error: {exc}")

    # Pad in case something went wrong
    while len(explanations) < len(top5):
        explanations.append("")

    # Cache for feedback
    global _last_recs
    _last_recs = {
        r["song"]["id"]: {"song": r["song"], "feature_scores": r["feature_scores"]}
        for r in top5
    }

    # Log
    try:
        app_logger.log_recommendation(
            query=vibe_text,
            user_profile=user_profile,
            retrieved_songs=retrieved_songs,
            ranked_results=top5,
            weights=current_weights,
        )
    except Exception as exc:
        print(f"[/recommend] logging error: {exc}")

    # Build response
    results = []
    for i, r in enumerate(top5):
        s = r["song"]
        results.append({
            "id": s["id"],
            "title": s["title"],
            "artist": s["artist"],
            "genre": s["genre"],
            "mood": s["mood"],
            "energy": s["energy"],
            "acousticness": s["acousticness"],
            "score": round(r["total_score"], 3),
            "explanation": explanations[i],
            "feature_scores": {k: round(v, 3) for k, v in r["feature_scores"].items()},
            "reasons": r["reasons"],
        })

    debug = {
        "search_query": full_query,
        "llm_extraction": llm_extraction,
        "user_profile": user_profile,
        "retrieved_songs": [
            {
                "title": s["title"],
                "artist": s["artist"],
                "genre": s["genre"],
                "mood": s["mood"],
                "retrieval_score": round(retrieval_scores[i], 4),
            }
            for i, s in enumerate(retrieved_songs)
        ],
        "current_weights": {k: round(v, 4) for k, v in current_weights.items()},
    }

    return jsonify({"results": results, "debug": debug})


@app.route("/feedback", methods=["POST"])
def feedback():
    data = request.get_json(force=True)
    song_id = int(data.get("song_id", -1))
    action = data.get("action", "")

    if action not in ("like", "dislike"):
        return jsonify({"error": "action must be 'like' or 'dislike'"}), 400

    cached = _last_recs.get(song_id)
    if not cached:
        return jsonify({"error": "Song not in recent recommendations"}), 404

    weights_before = _feedback.get_weights()
    new_weights = _feedback.update(cached["song"], cached["feature_scores"], action)

    try:
        app_logger.log_feedback(
            song_title=cached["song"]["title"],
            action=action,
            weights_before=weights_before,
            weights_after=new_weights,
        )
    except Exception as exc:
        print(f"[/feedback] logging error: {exc}")

    return jsonify({"weights": {k: round(v, 4) for k, v in new_weights.items()}})


@app.route("/weights")
def get_weights():
    return jsonify({"weights": {k: round(v, 4) for k, v in _feedback.get_weights().items()}})


@app.route("/weights/reset", methods=["POST"])
def reset_weights():
    _feedback.reset()
    return jsonify({"weights": _feedback.get_weights(), "message": "Weights reset to defaults"})


@app.route("/logs")
def get_logs():
    return jsonify({"logs": app_logger.get_recent(20)})


if __name__ == "__main__":
    print("Starting VibeSync at http://localhost:5000")
    app.run(debug=True, port=5000)
