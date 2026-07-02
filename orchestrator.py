"""Phase 1: the search-blind orchestrator.

WHY THIS MODULE HAS NO SEARCH ACCESS
------------------------------------
The orchestrator plans the whole research effort but is *structurally*
forbidden from searching: this module imports only ``dataclasses`` --
never ``search`` -- so there is no code path by which the planner can
peek at the corpus. The reasoning, mirrored from the architecture of
the open-source deep-research platform Onyx, is behavioral: a planner
that can search starts answering sub-questions itself instead of
decomposing the task well. Give the planner a retrieval tool and it
drifts into "let me just check one thing", burns its budget on shallow
lookups, and hands researchers vague leftovers. Take the tool away and
its only way to make progress is to write coherent, self-contained
task briefs -- which is exactly the artifact the next phase needs.

The second structural rule enforced here is depth: the hierarchy is
exactly two levels (orchestrator -> researchers). Researchers never
spawn sub-researchers, because every extra summarization layer is a
lossy re-interpretation that distorts information before it reaches
the final report.

In a production system, ``plan()`` would be a single LLM call whose
prompt contains the user query and the aspect vocabulary below but no
tool definitions. Here a rule-based expansion stands in for the LLM so
the demo runs fully offline.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# Small local stopword list. The orchestrator gets its own trivial
# text utilities precisely so it never needs to import search.py.
_STOPWORDS = {
    "a", "an", "the", "are", "is", "was", "were", "be", "been", "am",
    "of", "in", "on", "for", "to", "from", "with", "and", "or", "as",
    "at", "by", "it", "its", "this", "that", "these", "those", "do",
    "does", "did", "can", "could", "should", "would", "will", "what",
    "which", "who", "how", "when", "where", "why", "i", "we", "you",
    "they", "he", "she", "my", "our", "your", "their", "not", "no",
    "if", "than", "then", "so", "very", "really", "about", "into",
    "over", "under",
}


def _words(text: str) -> list[str]:
    """Split into lowercase words using only str methods (no imports)."""
    cleaned = "".join(ch if ch.isalnum() else " " for ch in text.lower())
    return cleaned.split()


def _stem(word: str) -> str:
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def _content_words(query: str) -> list[str]:
    return [w for w in _words(query) if w not in _STOPWORDS]


@dataclass
class TaskBrief:
    """A self-contained assignment handed to exactly one researcher.

    Because the orchestrator cannot search, everything a researcher
    needs must be written down here: what to establish (objective),
    what would count as an answer (key_questions), and where to start
    looking (search_terms). The brief is the contract between the two
    hierarchy levels.
    """

    direction: str
    objective: str
    key_questions: list[str] = field(default_factory=list)
    search_terms: list[str] = field(default_factory=list)
    priority: int = 1


# Aspect templates: the generic "shapes" of research directions the
# planner knows how to instantiate for any topic X. Trigger words are
# matched (stemmed) against the user query to prioritize directions.
_ASPECT_TEMPLATES = [
    {
        "name": "Core mechanism and definition of {topic}",
        "objective": (
            "Establish what {topic} are and the physical mechanism by "
            "which they operate."
        ),
        "questions": [
            "How do {topic} work at a mechanical level?",
            "What defines {topic} compared to conventional equipment?",
        ],
        "terms": [
            "how {topic} work",
            "{topic} mechanism",
            "{topic} refrigerant cycle",
            "{topic} definition",
        ],
        "triggers": {"work", "mechanism", "definition", "principle", "explain"},
    },
    {
        "name": "Quantitative performance of {topic}",
        "objective": (
            "Quantify the performance of {topic}: efficiency metrics, "
            "operating range, and behavior under demanding conditions."
        ),
        "questions": [
            "What efficiency do {topic} achieve and how is it measured?",
            "How does performance change in cold weather?",
            "What capacity or output limits apply?",
        ],
        "terms": [
            "{topic} efficiency",
            "{topic} coefficient of performance",
            "{topic} performance cold climate",
            "{topic} winter capacity",
            "{topic} defrost low temperature",
        ],
        "triggers": {"efficiency", "efficient", "performance", "cold",
                     "climate", "winter", "capacity"},
    },
    {
        "name": "Costs and economics of {topic}",
        "objective": (
            "Assess the economics of {topic}: upfront cost, operating "
            "cost, and available financial incentives."
        ),
        "questions": [
            "What do {topic} cost to install?",
            "What do {topic} cost to operate?",
            "What incentives reduce the net cost?",
        ],
        "terms": [
            "{topic} installation cost",
            "{topic} operating cost",
            "{topic} savings",
            "{topic} incentives rebates tax credit",
        ],
        "triggers": {"cost", "price", "cheap", "expensive", "save",
                     "saving", "economic", "afford"},
    },
    {
        "name": "Limitations and failure modes of {topic}",
        "objective": (
            "Identify where {topic} struggle: performance limits, "
            "common problems, comfort issues, and maintenance burden."
        ),
        "questions": [
            "Under what conditions do {topic} underperform or fail?",
            "What comfort, noise, or reliability complaints arise?",
            "What backup or mitigation strategies exist?",
        ],
        "terms": [
            "{topic} limitations problems",
            "{topic} cold weather capacity decline",
            "{topic} noise",
            "{topic} maintenance lifespan",
            "{topic} defrost winter",
            "{topic} backup heat",
        ],
        "triggers": {"problem", "limitation", "fail", "failure", "cold",
                     "climate", "noise", "reliable", "reliability"},
    },
    {
        "name": "Comparison of {topic} with alternatives",
        "objective": (
            "Compare {topic} directly against the alternatives named or "
            "implied in the query, across efficiency, emissions, comfort, "
            "and cost."
        ),
        "questions": [
            "How do {topic} compare with the main alternatives?",
            "Under what conditions does each option win?",
            "What does switching from the alternative involve?",
        ],
        "terms": [
            "{topic} versus alternatives comparison",
            "{topic} compared emissions comfort",
            "{topic} replacement",
            "{topic} dual fuel switch",
        ],
        "triggers": {"replacement", "replace", "versus", "v", "alternative",
                     "better", "compare", "comparison", "instead", "gas",
                     "furnace", "boiler"},
    },
    {
        "name": "Practical adoption considerations for {topic}",
        "objective": (
            "Cover what adopting {topic} involves in practice: sizing, "
            "installation quality, grid or infrastructure effects, and "
            "policy context."
        ),
        "questions": [
            "What determines a successful installation of {topic}?",
            "What system-level effects does widespread adoption have?",
            "What regulatory or refrigerant issues affect buyers?",
        ],
        "terms": [
            "{topic} sizing installation quality",
            "{topic} grid impact adoption",
            "{topic} refrigerant regulation",
            "{topic} incentives eligibility",
        ],
        "triggers": {"adopt", "adoption", "install", "installation",
                     "grid", "policy", "incentive", "practical"},
    },
]

MAX_DIRECTIONS = 6


def extract_topic(query: str) -> str:
    """Pick a short topic phrase: the first two content words of the query."""
    content = _content_words(query)
    if not content:
        return query.strip().rstrip("?") or "the topic"
    return " ".join(content[:2])


def plan(query: str, max_directions: int = MAX_DIRECTIONS) -> list[TaskBrief]:
    """Decompose the user query into up to ``max_directions`` task briefs.

    Priorities come from stemmed word overlap between the query and
    each aspect's trigger vocabulary -- a stand-in for the judgment an
    LLM planner would apply. Every brief also carries the "essence" of
    the original query as a final broad search term, so no researcher
    loses sight of the user's actual question.
    """
    topic = extract_topic(query)
    query_stems = {_stem(w) for w in _content_words(query)}
    essence = " ".join(_content_words(query))

    briefs: list[TaskBrief] = []
    for template in _ASPECT_TEMPLATES:
        overlap = len(query_stems & set(template["triggers"]))
        terms = [t.format(topic=topic) for t in template["terms"]]
        if essence and essence not in terms:
            terms.append(essence)
        briefs.append(
            TaskBrief(
                direction=template["name"].format(topic=topic),
                objective=template["objective"].format(topic=topic),
                key_questions=[q.format(topic=topic) for q in template["questions"]],
                search_terms=terms,
                priority=1 + overlap,
            )
        )

    order = {id(b): i for i, b in enumerate(briefs)}
    briefs.sort(key=lambda b: (-b.priority, order[id(b)]))
    return briefs[:max_directions]
