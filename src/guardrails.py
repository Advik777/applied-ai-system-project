"""
Guardrails module.

Two checkpoints:
  1. validate_input(vibe_text)  — called before the LLM sees user text.
  2. validate_llm_output(data)  — called on the LLM's structured JSON response.

Each returns (is_valid: bool, reason: str).
"""

MAX_VIBE_LENGTH = 300

ALLOWED_GENRES = {
    "pop", "lofi", "rock", "ambient", "jazz", "synthwave",
    "indie pop", "classical", "electronic", "folk", "rap", "metal", "reggae", "soul",
}
ALLOWED_MOODS = {
    "happy", "chill", "intense", "relaxed", "focused", "moody",
    "dreamy", "energetic", "nostalgic", "confident", "aggressive", "laid-back", "soulful",
}

# Keywords that suggest prompt-injection or off-topic abuse
_BLOCKED_PATTERNS = [
    "ignore previous", "ignore above", "ignore all", "disregard",
    "system prompt", "you are now", "act as", "jailbreak",
    "forget instructions", "new instructions",
]


def validate_input(vibe_text: str) -> tuple:
    """
    Validate user-supplied vibe text before it reaches the LLM.

    Checks:
    - Not empty
    - Within length limit
    - No prompt-injection patterns
    - Printable characters only
    """
    text = vibe_text.strip()

    if not text:
        return False, "Vibe text is empty."

    if len(text) > MAX_VIBE_LENGTH:
        return False, f"Vibe text too long ({len(text)} chars). Max is {MAX_VIBE_LENGTH}."

    lower = text.lower()
    for pattern in _BLOCKED_PATTERNS:
        if pattern in lower:
            return False, f"Input contains disallowed phrase: \"{pattern}\"."

    if not all(c.isprintable() for c in text):
        return False, "Input contains non-printable characters."

    return True, "OK"


def validate_llm_output(data: dict) -> tuple:
    """
    Validate the structured JSON returned by the LLM before it's used
    to build the user profile or generate explanations.

    Cleans/clamps values in-place and returns the sanitized dict.
    Returns (sanitized_dict, reason) where reason is 'OK' or a warning.
    """
    if not isinstance(data, dict):
        return {}, "LLM output was not a dict."

    warnings = []

    # suggested_genre
    genre = data.get("suggested_genre")
    if genre is not None and genre not in ALLOWED_GENRES:
        warnings.append(f"Unknown genre '{genre}' removed.")
        data["suggested_genre"] = None

    # suggested_mood
    mood = data.get("suggested_mood")
    if mood is not None and mood not in ALLOWED_MOODS:
        warnings.append(f"Unknown mood '{mood}' removed.")
        data["suggested_mood"] = None

    # suggested_energy — clamp to [0.0, 1.0]
    energy = data.get("suggested_energy")
    if energy is not None:
        try:
            energy = float(energy)
            data["suggested_energy"] = max(0.0, min(1.0, energy))
        except (ValueError, TypeError):
            warnings.append("Invalid energy value removed.")
            data["suggested_energy"] = None

    # suggested_acoustic — must be bool or None
    acoustic = data.get("suggested_acoustic")
    if acoustic is not None and not isinstance(acoustic, bool):
        warnings.append("Invalid acoustic value removed.")
        data["suggested_acoustic"] = None

    # search_query — strip and truncate
    query = data.get("search_query")
    if query is not None:
        data["search_query"] = str(query).strip()[:100]

    reason = "; ".join(warnings) if warnings else "OK"
    return data, reason
