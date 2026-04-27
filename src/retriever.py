"""
RAG retrieval module.
Builds a TF-IDF index over song context_tags + description and retrieves
the top-k most relevant songs for a given free-text query.
"""
import csv
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_songs(csv_path: str = None) -> list:
    """Load all songs from CSV, including context_tags and description."""
    if csv_path is None:
        csv_path = DATA_DIR / "songs.csv"
    songs = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            songs.append({
                "id": int(row["id"]),
                "title": row["title"],
                "artist": row["artist"],
                "genre": row["genre"],
                "mood": row["mood"],
                "energy": float(row["energy"]),
                "tempo_bpm": float(row["tempo_bpm"]),
                "valence": float(row["valence"]),
                "danceability": float(row["danceability"]),
                "acousticness": float(row["acousticness"]),
                "context_tags": row.get("context_tags", ""),
                "description": row.get("description", ""),
            })
    return songs


class Retriever:
    """
    TF-IDF based retriever. Builds an index at init time; call retrieve() per query.
    Each song is represented as: genre + mood + context_tags + description + title.
    """

    def __init__(self, songs: list):
        self.songs = songs
        self._build_index()

    def _song_text(self, song: dict) -> str:
        return " ".join([
            song["genre"],
            song["mood"],
            song["context_tags"].replace(",", " "),
            song["description"],
            song["title"],
            song["artist"],
        ])

    def _build_index(self):
        corpus = [self._song_text(s) for s in self.songs]
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.tfidf_matrix = self.vectorizer.fit_transform(corpus)

    def retrieve(self, query: str, k: int = 10) -> tuple:
        """
        Return (retrieved_songs, retrieval_scores) for the top-k matches.
        Falls back to returning all songs if no text overlap is found.
        """
        query_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self.tfidf_matrix)[0]
        top_k_idx = scores.argsort()[-k:][::-1]

        retrieved, retrieval_scores = [], []
        for idx in top_k_idx:
            if scores[idx] > 0:
                retrieved.append(self.songs[idx])
                retrieval_scores.append(float(scores[idx]))

        # Fallback: return all songs when the query has no text overlap
        if not retrieved:
            retrieved = list(self.songs[:k])
            retrieval_scores = [0.0] * len(retrieved)

        return retrieved, retrieval_scores
