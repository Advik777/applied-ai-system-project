"""
LLM integration — Ollama (local, free, no API key needed).

Prerequisites:
  1. Install Ollama: https://ollama.com/download
  2. Pull the model: ollama pull llama3.1:8b
  3. Ollama runs automatically in the background after install.

Two responsibilities:
  1. understand_query()      — parse free-text vibe -> structured music preferences
  2. generate_explanations() — one natural-language explanation per top-5 song

Falls back gracefully if Ollama isn't running or the model isn't pulled.
"""
import json

import ollama

MODEL = "llama3.1:8b"

ALL_GENRES = [
    "pop", "lofi", "rock", "ambient", "jazz", "synthwave",
    "indie pop", "classical", "electronic", "folk", "rap", "metal", "reggae", "soul",
]
ALL_MOODS = [
    "happy", "chill", "intense", "relaxed", "focused", "moody",
    "dreamy", "energetic", "nostalgic", "confident", "aggressive", "laid-back", "soulful",
]


def _chat(prompt: str) -> str:
    """Send a single-turn prompt to Ollama and return the response text."""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0.3},
    )
    return response.message.content


def _strip_fences(text: str) -> str:
    """Remove markdown code fences if the model wrapped its JSON output."""
    for fence in ("```json", "```"):
        if fence in text:
            text = text.split(fence, 1)[1]
            if "```" in text:
                text = text.rsplit("```", 1)[0]
            return text.strip()
    return text.strip()


def understand_query(user_text: str) -> dict:
    """
    Ask llama3.1:8b to extract structured music preferences from a free-text vibe.

    Returns a dict with keys: suggested_genre, suggested_mood, suggested_energy,
    suggested_acoustic, search_query.  Returns {} on failure.
    """
    if not user_text.strip():
        return {}

    prompt = f"""Extract music preferences from the vibe description below. Return ONLY a valid JSON object, no explanation.

Vibe: "{user_text}"

Available genres: {', '.join(ALL_GENRES)}
Available moods: {', '.join(ALL_MOODS)}

JSON keys (use null when uncertain):
- "suggested_genre": one of the available genres or null
- "suggested_mood": one of the available moods or null
- "suggested_energy": float 0.0-1.0 (chill/soft->0.2-0.4, moderate->0.4-0.6, pumped/intense->0.7-1.0) or null
- "suggested_acoustic": true for acoustic/organic, false for electronic/produced, or null
- "search_query": 3-8 word string capturing the core vibe"""

    try:
        raw = _chat(prompt)
        return json.loads(_strip_fences(raw))
    except Exception as exc:
        print(f"[llm.understand_query] failed: {exc}")
        return {}


def generate_explanations(user_profile: dict, ranked_results: list) -> list:
    """
    Generate one short explanation per recommended song.
    Returns a list of strings the same length as ranked_results.
    Falls back to rule-based strings on failure.
    """
    n = len(ranked_results)

    songs_block = "\n".join(
        f"{i+1}. \"{r['song']['title']}\" by {r['song']['artist']} "
        f"[{r['song']['genre']}, {r['song']['mood']}, "
        f"energy={r['song']['energy']:.2f}, acousticness={r['song']['acousticness']:.2f}] "
        f"score={r['total_score']:.2f}"
        for i, r in enumerate(ranked_results)
    )

    profile_parts = []
    if user_profile.get("vibe_text"):
        profile_parts.append(f"vibe: \"{user_profile['vibe_text']}\"")
    if user_profile.get("genre") not in (None, "", "any"):
        profile_parts.append(f"genre: {user_profile['genre']}")
    if user_profile.get("mood") not in (None, "", "any"):
        profile_parts.append(f"mood: {user_profile['mood']}")
    profile_parts.append(f"energy target: {float(user_profile.get('energy', 0.5)):.2f}")
    profile_parts.append("prefers: " + ("acoustic" if user_profile.get("likes_acoustic") else "electronic"))
    profile_str = " | ".join(profile_parts) if profile_parts else "general listener"

    prompt = f"""You are a music recommendation assistant. Write a short (max 25 words) explanation for why each song suits this listener. Return ONLY a JSON array of exactly {n} strings, no extra text.

Listener: {profile_str}

Songs:
{songs_block}

Return exactly {n} strings in a JSON array."""

    try:
        raw = _chat(prompt)
        parsed = json.loads(_strip_fences(raw))
        if isinstance(parsed, list) and len(parsed) == n:
            return [str(e) for e in parsed]
    except Exception as exc:
        print(f"[llm.generate_explanations] failed: {exc}")

    return [_fallback_explanation(r, user_profile) for r in ranked_results]


def _fallback_explanation(result: dict, user_profile: dict) -> str:
    song = result["song"]
    parts = []
    if song["genre"] == user_profile.get("genre"):
        parts.append(f"{song['genre']} genre match")
    if abs(song["energy"] - float(user_profile.get("energy", 0.5))) < 0.15:
        parts.append(f"energy {song['energy']:.2f} close to your target")
    if not parts:
        parts.append(f"score {result['total_score']:.2f}")
    return f"{song['title']} — " + ", ".join(parts) + "."
