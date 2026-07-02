"""Run the full three-phase pipeline on a demo query.

    python main.py

Phase 1: the search-blind orchestrator decomposes the query into task
briefs. Phase 2: up to MAX_RESEARCHERS isolated researchers work the
top-priority briefs against the corpus. Phase 3: a deterministic
synthesizer merges their intermediate reports into one final report
with a unified citation map.
"""

from __future__ import annotations

from corpus import CORPUS, CORPUS_BY_ID
from orchestrator import plan
from researcher import Researcher
from search import SearchEngine
from synthesis import synthesize

MAX_RESEARCHERS = 3

DEMO_QUERY = (
    "Are heat pumps a good replacement for gas furnaces in cold climates?"
)


def _banner(text: str) -> None:
    print("=" * 64)
    print(text)
    print("=" * 64)


def main() -> None:
    _banner("PHASE 1 | Search-blind orchestrator decomposes the query")
    print(f"Query: {DEMO_QUERY}")
    print()

    briefs = plan(DEMO_QUERY)
    print(f"Planned {len(briefs)} research directions:")
    for i, brief in enumerate(briefs, start=1):
        print(f"  {i}. (priority {brief.priority}) {brief.direction}")
        print(f"     objective: {brief.objective}")
    print()

    selected = briefs[:MAX_RESEARCHERS]
    print(
        f"Dispatching {len(selected)} researcher(s) for the "
        "top-priority briefs."
    )
    print()

    _banner("PHASE 2 | Researchers run search/read/think cycles")
    engine = SearchEngine(CORPUS)
    reports = []
    for i, brief in enumerate(selected, start=1):
        researcher = Researcher(f"researcher-{i}", brief, engine)
        print(f"  {researcher.name}: {brief.direction}")
        report = researcher.run(log=print)
        reports.append(report)
        print(
            f"    [{researcher.name}] done: {report.cycles_used} cycle(s), "
            f"{report.docs_read} doc(s) read, "
            f"{len(report.findings)} finding(s), "
            f"{len(report.citations)} local citation(s)"
        )
        print()

    _banner("PHASE 3 | Deterministic synthesis (no LLM, verbatim merge)")
    total_local = sum(len(r.citations) for r in reports)
    final_report = synthesize(DEMO_QUERY, reports, CORPUS_BY_ID)
    unique_sources = final_report.count("\n[")  # lines in the Sources list
    print(
        f"Merged {len(reports)} intermediate report(s): {total_local} local "
        f"citation(s) deduped and renumbered into {unique_sources} global "
        "source(s)."
    )
    print()

    print(final_report)


if __name__ == "__main__":
    main()
