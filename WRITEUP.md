# Talent Market Scout: write-up

## Architecture
`intake -> assess <-> clarify -> plan -> review -> fetch <-> broaden -> analyse_batch (parallel) -> write_brief`

The typed state holds the request, the LLM's assessment, questions and answers, the search plan,
deduplicated postings, the match count, the retry counter, errors, per-posting facts and the final brief.
`errors` and `facts` use an additive reducer so parallel batches can merge safely.

Both routing decisions are conditional edges. The LLM reads and writes language (triage, tool calls,
skill extraction, summary and outlook); Python computes every count, percentage and salary figure, so
numbers trace back to postings. Confidence: High from 30 supporting postings, Medium from 10, else Low.
Broadening is deterministic: first 90 days and full-text search, then the whole country.

## Human-in-the-loop
`clarify` calls `interrupt()` and `Command(resume=...)` continues the same thread through `MemorySaver`.
The LLM call sits in `assess`, not `clarify`, because an interrupted node re-runs from its start.
At most two clarification rounds, then assumptions are recorded. An optional second pause approves the plan.

## Failure modes
- Shortened descriptions hide skills, and relevance is judged by the model.
- Deduplication by title, company and location can merge separate openings or miss reworded reposts.
- Pay is often undisclosed (especially in India), and period inference is a heuristic.
- Skill alias merging covers only a short list.
- The confidence thresholds are chosen by judgement, not validated.
- Skill shares were low in my runs (often 5% or less), so skill rankings are weak evidence.
- The summary can claim more than the data shows, such as talent supply or how quickly candidates find jobs.
- The suggested job title sometimes reads like a report heading instead of a job ad title.
- The currency box is not validated. A wrong entry falls back to local currency with only a note in the run notes.
- The model chooses the search titles, but the code overrides its location and date filters for consistency.

## What's next
Full descriptions from a second source, embedding-based skill merging, persistent checkpoints and a
preference store, a labelled test set for skill extraction, and unit tests for routing and pay maths.
