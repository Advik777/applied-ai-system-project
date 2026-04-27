# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Setup
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run the web app (requires ANTHROPIC_API_KEY env var)
python web/app.py                  # → http://localhost:5000

# Run the original CLI tool
python -m src.main

# Run unit tests
pytest

# Run a single test
pytest tests/test_recommender.py::test_recommend_returns_songs_sorted_by_score

# Run stress tests with diverse user profiles
python test_profiles.py
```

## Architecture

Two independent recommendation paths share the song catalog (`data/songs.csv`, 17 songs).

---

### Web app — full RAG pipeline (`web/` + `src/`)

**Entry point:** `web/app.py` (Flask, port 5000)

**Request flow for `POST /recommend`:**
1. `src/llm.py::understand_query()` — Claude parses free-text vibe → `{suggested_genre, suggested_mood, suggested_energy, suggested_acoustic, search_query}`
2. Merge LLM output with explicit form inputs (form inputs take priority)
3. `src/retriever.py::Retriever.retrieve()` — TF-IDF cosine similarity over `context_tags + description` returns top-10 songs
4. `src/scorer.py::score_songs()` — scores retrieved subset with current dynamic weights
5. `src/ranker.py::rank()` — top-5 by score
6. `src/llm.py::generate_explanations()` — Claude writes one natural-language explanation per song
7. `src/logger.py` — appends to `logs/interactions.json`

**Other routes:**
- `POST /feedback` — like/dislike a song; `src/feedback.py::FeedbackHandler.update()` adjusts weights in memory
- `GET  /weights` — current weight dict
- `POST /weights/reset` — restore defaults
- `GET  /logs` — recent 20 interactions

**Frontend:** `web/templates/index.html` + `web/static/style.css` + `web/static/script.js` (vanilla JS, no framework). All dynamic content fetched via `fetch()` against the Flask JSON API.

---

### CLI tool — original implementation (`src/recommender.py`)

Used by `src/main.py` (functional) and `tests/` (OOP). Two parallel implementations in one file:
- **Functional:** `load_songs()` / `score_song()` / `recommend_songs()`
- **OOP:** `Song` dataclass, `UserProfile` dataclass, `Recommender` class

---

### Scoring algorithm

Web app base weights (sum to 1.0); adjusted dynamically by feedback:

| Feature | Base weight | Method |
|---|---|---|
| Genre | 0.40 | Binary (1.0 if match, else 0.0) |
| Mood | 0.20 | Binary |
| Energy | 0.20 | Gaussian σ=0.2: `exp(-Δ²/(2×0.04))` |
| Acousticness | 0.20 | Gaussian σ=0.2 |

When genre or mood is "any", feature score is 0.5 (neutral). Feedback boosts/reduces the weight of features that scored ≥ 0.6 on a liked/disliked song, then renormalizes to sum to 1.0.

The CLI tool (`src/recommender.py`) uses different legacy weights (genre=1.0, mood=0.0, energy=2.0/4, acoustic=1.0/4) documented in `model_card.md`.

---

### Data

`data/songs.csv` has two extra columns added for the web app:
- `context_tags` — comma-separated keywords used by TF-IDF retrieval
- `description` — free-text sentence used by TF-IDF retrieval

`logs/interactions.json` — append-only JSON array; each entry is either `type: "recommendation"` or `type: "feedback"`.

---

### Module responsibilities

| File | Role |
|---|---|
| `src/retriever.py` | `load_songs()` + `Retriever` (TF-IDF index + cosine retrieval) |
| `src/scorer.py` | `score_songs()` with dynamic weights; `DEFAULT_WEIGHTS` constant |
| `src/ranker.py` | `rank(scored, k)` — sort + truncate |
| `src/feedback.py` | `FeedbackHandler` — in-memory weight state, `update()`, `reset()` |
| `src/logger.py` | `log_recommendation()`, `log_feedback()`, `get_recent()` |
| `src/llm.py` | Claude API calls — `understand_query()`, `generate_explanations()` |
| `web/app.py` | Flask routes; holds global `Retriever` + `FeedbackHandler` singletons |
