"""Text normalization utilities for the fake-news classifier.

The preprocessing layer is deliberately implemented as a scikit-learn
transformer so the exact same cleaning logic is serialized inside the trained
pipeline. That prevents training/serving skew when the model is used by CLI
tools now and FastAPI endpoints later.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable

from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

URL_PATTERN = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
NON_ALPHA_PATTERN = re.compile(r"[^a-z\s]")
WHITESPACE_PATTERN = re.compile(r"\s+")

DOMAIN_STOP_WORDS = {
    "said",
    "says",
    "say",
    "report",
    "reports",
    "reported",
    "news",
    "article",
    "update",
}

STOP_WORDS = ENGLISH_STOP_WORDS.union(DOMAIN_STOP_WORDS)


def normalize_text(text: str) -> str:
    """Lowercase text, remove URLs/noise, and normalize whitespace."""

    ascii_text = (
        unicodedata.normalize("NFKD", text)
        .encode("ascii", "ignore")
        .decode("ascii")
    )
    lowered = ascii_text.lower()
    without_urls = URL_PATTERN.sub(" ", lowered)
    letters_only = NON_ALPHA_PATTERN.sub(" ", without_urls)
    return WHITESPACE_PATTERN.sub(" ", letters_only).strip()


def lemmatize_token(token: str) -> str:
    """Apply a small deterministic lemmatizer for the MVP pipeline.

    This avoids runtime downloads for NLTK or spaCy language data while still
    reducing common inflected English forms. A spaCy-backed lemmatizer can be
    swapped in later without changing the model interface.
    """

    irregular = {
        "children": "child",
        "people": "person",
        "men": "man",
        "women": "woman",
        "was": "be",
        "were": "be",
        "has": "have",
        "had": "have",
    }
    if token in irregular:
        return irregular[token]

    suffix_rules = (
        ("ies", "y", 4),
        ("sses", "ss", 5),
        ("ing", "", 5),
        ("edly", "e", 6),
        ("ed", "", 4),
        ("ly", "", 5),
        ("s", "", 4),
    )

    for suffix, replacement, min_length in suffix_rules:
        if len(token) >= min_length and token.endswith(suffix):
            return token[: -len(suffix)] + replacement

    return token


def tokenize(text: str) -> list[str]:
    """Tokenize, remove stop words, and lemmatize one text document."""

    normalized = normalize_text(text)
    tokens = normalized.split()
    return [
        lemma
        for token in tokens
        if len(token) > 2 and token not in STOP_WORDS
        for lemma in [lemmatize_token(token)]
        if lemma and lemma not in STOP_WORDS
    ]


class NewsTextPreprocessor(BaseEstimator, TransformerMixin):
    """Scikit-learn compatible text preprocessor."""

    def fit(
        self,
        x: Iterable[str],
        y: Iterable[int] | None = None,
    ) -> NewsTextPreprocessor:
        """Return self because preprocessing has no fitted state."""

        return self

    def transform(self, x: Iterable[str]) -> list[str]:
        """Convert each raw document into a cleaned token string."""

        return [" ".join(tokenize(str(text))) for text in x]
