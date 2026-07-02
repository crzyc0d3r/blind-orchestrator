"""Phase 3: fully deterministic synthesis.

No LLM (and no LLM stand-in) runs in this phase, on purpose. Every
summarization pass is a chance for information to be re-interpreted,
softened, or subtly changed, so the final merge does none: findings
are carried over *verbatim* from the intermediate reports. The only
work done here is bookkeeping:

  1. collect all intermediate reports in dispatch order,
  2. build one global source list deduped by document id (a document
     cited by three researchers appears exactly once),
  3. remap every local citation number to its global number, and
  4. render a single Markdown report with a unified "Sources" section.

Because every step is a pure function of its inputs, the same
intermediate reports always produce byte-identical final reports.
"""

from __future__ import annotations

from researcher import IntermediateReport


def build_global_citation_map(
    reports: list[IntermediateReport],
) -> dict[str, int]:
    """Assign each cited doc id a global number by order of first citation.

    Iterates reports in order and, within each report, findings in
    order, so numbering follows the reading order of the final report.
    Deduplication is inherent: a doc id gets a number the first time it
    is seen and keeps it forever after.
    """
    global_by_doc: dict[str, int] = {}
    for report in reports:
        for finding in report.findings:
            for local in finding.local_citations:
                doc_id = report.citations[local]
                if doc_id not in global_by_doc:
                    global_by_doc[doc_id] = len(global_by_doc) + 1
        # Cover any table entries not referenced by a finding (defensive;
        # normally every table entry is cited at least once).
        for doc_id in report.citations.values():
            if doc_id not in global_by_doc:
                global_by_doc[doc_id] = len(global_by_doc) + 1
    return global_by_doc


def synthesize(
    query: str,
    reports: list[IntermediateReport],
    corpus_by_id: dict[str, dict],
) -> str:
    """Merge intermediate reports into one final Markdown report string."""
    global_by_doc = build_global_citation_map(reports)

    lines: list[str] = []
    lines.append("# Research Report")
    lines.append("")
    lines.append(f"**Query:** {query}")
    lines.append("")

    for section_num, report in enumerate(reports, start=1):
        lines.append(f"## {section_num}. {report.direction}")
        lines.append("")
        lines.append(f"*Objective:* {report.objective}")
        lines.append("")
        if not report.findings:
            lines.append("_No findings were extracted for this direction._")
            lines.append("")
            continue
        for finding in report.findings:
            markers = "".join(
                f"[{global_by_doc[report.citations[local]]}]"
                for local in finding.local_citations
            )
            # Verbatim carry-over: finding.text is untouched.
            lines.append(f"- {finding.text} {markers}")
        lines.append("")

    lines.append("## Sources")
    lines.append("")
    for doc_id, number in sorted(global_by_doc.items(), key=lambda kv: kv[1]):
        title = corpus_by_id[doc_id]["title"]
        lines.append(f"[{number}] {title} ({doc_id})")
    lines.append("")

    return "\n".join(lines)
