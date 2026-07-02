"""A tiny, deterministic keyword search engine over the inline corpus.

Only researchers (Phase 2) hold a handle to this module. The
orchestrator (Phase 1) deliberately never imports it -- see the
docstring in ``orchestrator.py`` for why.

Scoring is plain term-frequency overlap: every query token that
appears in a document contributes its (capped) term frequency, plus a
bonus for each *distinct* query token matched, so documents that cover
more of the query outrank documents that repeat one word. Ties break
on document id so results are fully deterministic.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

_TOKEN_RE = re.compile(r"[a-z0-9]+")

STOPWORDS = {
    "a", "an", "the", "and", "or", "of", "in", "on", "for", "to",
    "from", "with", "as", "at", "by", "is", "are", "was", "were",
    "be", "been", "it", "its", "this", "that", "these", "those",
    "can", "could", "should", "would", "will", "not", "no", "so",
    "than", "then", "into", "over", "under", "between", "per",
    "most", "more", "such", "if", "but", "do", "does", "did",
    "their", "they", "which", "what", "how", "when", "where", "why",
}


def _stem(token: str) -> str:
    """Very light plural folding: 'pumps' -> 'pump', 'climates' -> 'climate'."""
    if len(token) > 3 and token.endswith("s") and not token.endswith("ss"):
        return token[:-1]
    return token


def tokenize(text: str) -> list[str]:
    """Lowercase, split on non-alphanumerics, drop stopwords, fold plurals."""
    tokens = _TOKEN_RE.findall(text.lower())
    return [_stem(t) for t in tokens if t not in STOPWORDS and len(t) > 1]


@dataclass(frozen=True)
class SearchHit:
    doc_id: str
    score: float
    snippet: str


class SearchEngine:
    """Term-frequency search over a list of {id, title, text} documents."""

    def __init__(self, corpus: list[dict]) -> None:
        self._docs: dict[str, dict] = {doc["id"]: doc for doc in corpus}
        self._index: dict[str, dict[str, int]] = {}
        for doc in corpus:
            counts: dict[str, int] = {}
            for token in tokenize(doc["title"] + " " + doc["text"]):
                counts[token] = counts.get(token, 0) + 1
            self._index[doc["id"]] = counts

    def get_document(self, doc_id: str) -> dict:
        return self._docs[doc_id]

    def search(self, query: str, top_k: int = 4) -> list[SearchHit]:
        query_tokens = sorted(set(tokenize(query)))
        if not query_tokens:
            return []
        scored: list[tuple[float, str]] = []
        for doc_id, counts in self._index.items():
            tf_sum = 0.0
            distinct = 0
            for token in query_tokens:
                tf = counts.get(token, 0)
                if tf > 0:
                    distinct += 1
                    tf_sum += min(tf, 3)
            if distinct == 0:
                continue
            # Coverage bonus dominates: matching many different query
            # terms beats repeating one term many times.
            score = distinct * 2.0 + tf_sum * 0.25
            scored.append((score, doc_id))
        scored.sort(key=lambda pair: (-pair[0], pair[1]))
        hits: list[SearchHit] = []
        for score, doc_id in scored[:top_k]:
            text = self._docs[doc_id]["text"]
            snippet = text[:90].rstrip() + ("..." if len(text) > 90 else "")
            hits.append(SearchHit(doc_id=doc_id, score=score, snippet=snippet))
        return hits
