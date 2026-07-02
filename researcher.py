"""Phase 2: isolated researcher agents.

Each Researcher receives exactly one TaskBrief from the orchestrator
plus a handle to the search engine, and works alone -- researchers
never see each other's briefs or findings, and never spawn
sub-researchers (the hierarchy stays two levels deep by construction).

A researcher runs up to MAX_CYCLES search/read/think sub-cycles:

    search -- pop the next search term from the brief and query the engine
    read   -- open top hits that have not been read yet
    think  -- score each sentence of a new document against the brief
              and keep the most relevant one as a finding

Findings carry *local* citation numbers ([1], [2], ...) that are only
meaningful inside this researcher's IntermediateReport; the local
citation table maps them to document ids. Phase 3 remaps them
globally. In a production system the "think" step would be an LLM
extracting and phrasing findings; here deterministic sentence scoring
stands in for it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable, Optional

from search import SearchEngine, tokenize

_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


@dataclass
class Finding:
    """One verbatim sentence lifted from a document, with local citations."""

    text: str
    local_citations: list[int] = field(default_factory=list)


@dataclass
class IntermediateReport:
    """Everything one researcher hands to the synthesis phase."""

    direction: str
    objective: str
    findings: list[Finding] = field(default_factory=list)
    citations: dict[int, str] = field(default_factory=dict)  # local -> doc id
    cycles_used: int = 0
    docs_read: int = 0


class Researcher:
    """Runs one task brief to completion against the search engine."""

    MAX_CYCLES = 8
    HITS_PER_SEARCH = 3
    MAX_CONSECUTIVE_MISSES = 2

    def __init__(self, name: str, brief, engine: SearchEngine) -> None:
        self.name = name
        self.brief = brief
        self.engine = engine

    def _focus_tokens(self, current_term: str) -> set[str]:
        focus = " ".join(
            [self.brief.objective, current_term, *self.brief.key_questions]
        )
        return set(tokenize(focus))

    def _best_sentence(self, text: str, focus: set[str]) -> Optional[str]:
        """Pick the sentence with the largest keyword overlap with the brief."""
        best: Optional[str] = None
        best_score = 0
        for sentence in _SENTENCE_SPLIT_RE.split(text):
            sentence = sentence.strip()
            if not sentence:
                continue
            score = len(set(tokenize(sentence)) & focus)
            if score > best_score:
                best_score = score
                best = sentence
        return best  # None if no sentence overlaps the brief at all

    def run(self, log: Optional[Callable[[str], None]] = None) -> IntermediateReport:
        terms = list(self.brief.search_terms)
        read_ids: set[str] = set()
        local_by_doc: dict[str, int] = {}
        report = IntermediateReport(
            direction=self.brief.direction,
            objective=self.brief.objective,
        )
        misses = 0

        for cycle in range(1, self.MAX_CYCLES + 1):
            if not terms:
                break
            term = terms.pop(0)
            report.cycles_used = cycle

            hits = self.engine.search(term, top_k=self.HITS_PER_SEARCH)
            new_hits = [h for h in hits if h.doc_id not in read_ids]
            if log:
                log(
                    f"    [{self.name}] cycle {cycle}: "
                    f"search '{term}' -> {len(hits)} hit(s), "
                    f"{len(new_hits)} unread"
                )

            if not new_hits:
                misses += 1
                if misses >= self.MAX_CONSECUTIVE_MISSES:
                    if log:
                        log(
                            f"    [{self.name}] no new documents twice in a "
                            "row; stopping early"
                        )
                    break
                continue
            misses = 0

            focus = self._focus_tokens(term)
            for hit in new_hits:
                read_ids.add(hit.doc_id)
                doc = self.engine.get_document(hit.doc_id)
                sentence = self._best_sentence(doc["text"], focus)
                if sentence is None:
                    continue
                if hit.doc_id not in local_by_doc:
                    local_by_doc[hit.doc_id] = len(local_by_doc) + 1
                    report.citations[local_by_doc[hit.doc_id]] = hit.doc_id
                report.findings.append(
                    Finding(
                        text=sentence,
                        local_citations=[local_by_doc[hit.doc_id]],
                    )
                )

        report.docs_read = len(read_ids)
        return report
