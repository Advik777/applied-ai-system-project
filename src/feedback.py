"""
Feedback handler.
Adjusts feature weights in memory based on like/dislike signals.
Features that scored high on a liked song get a weight boost;
features that scored high on a disliked song get a weight reduction.
Weights are renormalized to sum to 1.0 after each update.
"""
from src.scorer import DEFAULT_WEIGHTS

LEARNING_RATE = 0.06
MIN_WEIGHT = 0.05
MATCH_THRESHOLD = 0.6  # a feature score above this is considered "contributing"


class FeedbackHandler:
    def __init__(self):
        self.weights = dict(DEFAULT_WEIGHTS)
        self.history: list = []

    def get_weights(self) -> dict:
        return dict(self.weights)

    def update(self, song: dict, feature_scores: dict, action: str) -> dict:
        """
        Update weights based on feedback action ('like' or 'dislike').
        Returns the new weights dict.
        """
        weights_before = dict(self.weights)
        sign = 1 if action == "like" else -1

        for feature in self.weights:
            score = feature_scores.get(feature, 0.5)
            if score >= MATCH_THRESHOLD:
                # This feature matched well — reward (like) or penalize (dislike)
                self.weights[feature] += sign * LEARNING_RATE * score

        # Clamp minimums and renormalize
        for k in self.weights:
            self.weights[k] = max(MIN_WEIGHT, self.weights[k])
        total = sum(self.weights.values())
        self.weights = {k: v / total for k, v in self.weights.items()}

        self.history.append({
            "song_id": song.get("id"),
            "song_title": song.get("title"),
            "action": action,
            "weights_before": weights_before,
            "weights_after": dict(self.weights),
        })

        return dict(self.weights)

    def reset(self):
        self.weights = dict(DEFAULT_WEIGHTS)
        self.history.clear()
