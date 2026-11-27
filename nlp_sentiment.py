"""Sentiment scoring of student feedback using a Transformer model.
Falls back to a small lexicon if transformers/torch/model are unavailable."""
import logging
from typing import List

from app import config

log = logging.getLogger(__name__)

NEG = {"bored", "lost", "confused", "tired", "hate", "quit", "stress", "stressed", "overwhelmed",
       "difficult", "hard", "pointless", "boring", "behind", "worried", "give", "drop", "alone", "struggling"}
POS = {"great", "love", "enjoy", "enjoying", "helpful", "good", "excited", "interesting", "easy",
       "confident", "happy", "learning", "clear", "motivated"}


class SentimentAnalyzer:
    def __init__(self):
        self._pipe = None
        self.backend = "lexicon"
        if config.USE_TRANSFORMERS:
            try:
                from transformers import pipeline
                self._pipe = pipeline(
                    "sentiment-analysis",
                    model="distilbert-base-uncased-finetuned-sst-2-english",
                    truncation=True,
                )
                self.backend = "transformers"
            except Exception as exc:  # offline / not installed
                log.warning("Transformers unavailable (%s). Using lexicon fallback.", exc)

    def _lexicon(self, text: str) -> float:
        words = [w.strip(".,!?").lower() for w in text.split()]
        if not words:
            return 0.0
        score = sum(w in POS for w in words) - sum(w in NEG for w in words)
        return max(-1.0, min(1.0, score / 3))

    def score(self, texts: List[str]) -> List[float]:
        """Return values in [-1, 1]; empty text -> 0 (neutral)."""
        out = [0.0] * len(texts)
        idx = [i for i, t in enumerate(texts) if isinstance(t, str) and t.strip()]
        if not idx:
            return out
        batch = [texts[i] for i in idx]
        if self._pipe is not None:
            results = self._pipe(batch, batch_size=32)
            for i, r in zip(idx, results):
                out[i] = r["score"] if r["label"] == "POSITIVE" else -r["score"]
        else:
            for i, t in zip(idx, batch):
                out[i] = self._lexicon(t)
        return out


_analyzer = None


def get_analyzer() -> SentimentAnalyzer:
    global _analyzer
    if _analyzer is None:
        _analyzer = SentimentAnalyzer()
    return _analyzer
