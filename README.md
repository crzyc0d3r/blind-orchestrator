# blind-orchestrator

A tiny, fully offline miniature of a deep-research pipeline whose
defining trick is that **the planner cannot search**. The architecture
mirrors the open-source deep-research platform
[Onyx](https://github.com/onyx-dot-app/onyx).

## The idea

**1. The orchestrator is search-blind.** The agent that plans the
whole research strategy has no search access at all — here that is
enforced structurally: `orchestrator.py` never imports the search
module, so there is no code path by which the planner can touch the
corpus. The reason is behavioral. A planner that *can* search starts
answering sub-questions itself: it burns its budget on shallow lookups,
anchors on whatever it happens to retrieve first, and hands the
researchers vague leftovers. Remove the tool and the planner's only
way to make progress is to write coherent, self-contained task briefs —
which is exactly the artifact the next phase needs.

**2. The hierarchy is exactly two levels deep.** Orchestrator →
researchers, and nothing below that. Researchers never spawn
sub-researchers, because every extra summarization layer is a lossy
re-interpretation: each hop compresses, paraphrases, and subtly
distorts information before it reaches the final report. Two levels
means findings pass through at most one summarizing agent.

**3. Synthesis is deterministic.** The final merge contains no LLM
(and, in this miniature, no LLM stand-in either). Findings are carried
over **verbatim** from the intermediate reports; the synthesizer only
does bookkeeping — dedupe sources by document id, remap each
researcher's local citation numbers (`[1]`, `[2]`, …) onto one global
numbering, and render a single Markdown report with a unified Sources
list. Nothing gets re-interpreted on the way out, and the same inputs
always produce a byte-identical report.

**Pipeline:** Phase 1, the search-blind orchestrator decomposes the
user query into up to 6 research directions. Phase 2, up to 3 isolated
researchers each run up to 8 search/read/think sub-cycles over the
corpus and produce an intermediate report with local citations.
Phase 3, the deterministic synthesizer merges everything.

**Where a real LLM would plug in.** In a production system, two spots
are LLM calls: the orchestrator's `plan()` (a prompt with the query
and aspect vocabulary but *no tool definitions*) and the researcher's
"think" step (extracting findings from retrieved text). Here both are
rule-based stand-ins so the demo runs with zero network access and
zero keys. If you swapped in a real model you would read something
like an `OPENAI_API_KEY` environment variable at those two points —
this demo neither needs nor checks it.

## Code map

| File | Responsibility |
| --- | --- |
| `corpus.py` | 14 short original documents about heat pumps for home heating (the inline "web") |
| `search.py` | Tiny keyword search engine: tokenize, term-frequency scoring, top-k hits with snippets |
| `orchestrator.py` | Phase 1 — search-blind planner; expands the query into prioritized `TaskBrief`s via aspect templates; imports only `dataclasses` |
| `researcher.py` | Phase 2 — `Researcher` runs up to 8 search/read/think cycles per brief; emits an `IntermediateReport` with local citations |
| `synthesis.py` | Phase 3 — deterministic merge: dedupe sources, remap local → global citation numbers, render final Markdown |
| `main.py` | Wires the three phases together on a demo query and prints progress plus the final report |
| `requirements.txt` | Empty on purpose — stdlib only |

## Architecture

```mermaid
flowchart TD
    Q[User query] --> O["Orchestrator<br/>(NO search tool)"]
    O --> B1[Task brief 1]
    O --> B2[Task brief 2]
    O --> B3[Task brief N]
    B1 --> R1[Researcher 1]
    B2 --> R2[Researcher 2]
    B3 --> R3[Researcher 3]
    C[(Document corpus)]
    R1 <-->|search / read / think<br/>up to 8 cycles| C
    R2 <-->|search / read / think| C
    R3 <-->|search / read / think| C
    R1 --> I1[Intermediate report<br/>local citations]
    R2 --> I2[Intermediate report<br/>local citations]
    R3 --> I3[Intermediate report<br/>local citations]
    I1 --> S["Deterministic synthesizer<br/>(no LLM: dedupe + renumber)"]
    I2 --> S
    I3 --> S
    S --> F[Final cited report]
```

## Run it

```
python main.py
```

Python 3.10+, no dependencies, no network, no API keys.

### Sample output (excerpt)

```
================================================================
PHASE 1 | Search-blind orchestrator decomposes the query
================================================================
Query: Are heat pumps a good replacement for gas furnaces in cold climates?

Planned 6 research directions:
  1. (priority 4) Comparison of heat pumps with alternatives
     objective: Compare heat pumps directly against the alternatives ...
  2. (priority 3) Quantitative performance of heat pumps
     ...

Dispatching 3 researcher(s) for the top-priority briefs.

================================================================
PHASE 2 | Researchers run search/read/think cycles
================================================================
  researcher-1: Comparison of heat pumps with alternatives
    [researcher-1] cycle 1: search 'heat pumps versus alternatives comparison' -> 3 hit(s), 3 unread
    ...

================================================================
PHASE 3 | Deterministic synthesis (no LLM, verbatim merge)
================================================================

# Research Report

**Query:** Are heat pumps a good replacement for gas furnaces in cold climates?

## 1. Comparison of heat pumps with alternatives

- A gas furnace delivers hotter supply air and is unaffected by outdoor
  temperature, while a heat pump delivers milder air for longer periods
  at far higher efficiency. [1]
...

## Sources

[1] Heat Pumps Compared With Gas Furnaces (hp-07)
[2] Operating Costs Versus Gas (hp-06)
...
```

(Exact findings and numbering depend only on the corpus and query —
the run is fully deterministic.)
