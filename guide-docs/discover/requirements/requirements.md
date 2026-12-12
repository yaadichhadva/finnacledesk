# Requirements: Module 2 - RAG over the Finance Handbook

## Goal

Enable FinnacleDesk to answer Finance questions from the company handbook instead of from Gemini's general knowledge. The system finds the most relevant handbook rules using semantic search (embeddings and cosine similarity), gives them to Gemini as context, and shows as sources only the rule IDs that the search actually found. This prevents hallucinated rule IDs (like FIN-099) from appearing as authoritative sources.

## Functional Requirements

### FR1: Split handbook into searchable passages
The handbook text is split into 12 individual rule passages, one per rule. Each passage contains:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")
- `text`: The rule's content, from the end of its heading to the start of the next heading
- `full_content`: The combined text that gets embedded: `"{rule_id} {title}\n\n{text}"`

Section headings like "## Expense rules" are skipped; they belong to no rule.

**How tested:** `test_the_handbook_splits_into_its_12_rules()` checks that 12 rules are extracted. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has the correct title, contains "2,500", and doesn't swallow FIN-003.

### FR2: Search returns closest passages by meaning
Given a question, the search returns up to TOP_K (5) handbook passages, ordered best-first by semantic similarity. Each passage includes:
- The rule's metadata: `rule_id`, `title`, `text`, `source`
- A `score` from 0 to 1, where 1 means identical meaning and 0 means unrelated. The score is calculated as `1 - cosine_distance`, clamped to [0, 1].

The search uses Gemini's embedding model (the same one that embedded the passages) and Chroma's cosine distance metric.

**How tested:** `test_the_closest_rule_comes_first()` verifies that FIN-003 ranks first when the fake embedder points at it, with a score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks that scores are sorted descending, all between 0 and 1, and all required fields are present.

### FR3: Only real rule IDs appear as sources
When Gemini's reply mentions rule IDs, the system shows as citations only those IDs that the search actually found. If Gemini invents a rule ID that wasn't in the search results (like FIN-099), it is filtered out and never shown to the user.

The extraction finds all rule IDs in the reply matching the pattern `[A-Z]+-\d{3}` (uppercase letters, hyphen, three digits), keeps only those present in the search results, and returns them in the order they first appear in the reply.

**How tested:** `test_only_rule_ids_the_search_found_are_kept()` checks that "FIN-099" is removed when only FIN-001 and FIN-003 were found. `test_a_made_up_rule_is_never_shown_as_a_source()` runs through the full handler and confirms FIN-099 doesn't appear in citations even though Gemini mentioned it.

## Guardrails

### G1: No hallucinated sources
A rule ID that the search didn't find must never appear in the citations list, even if Gemini mentions it in the reply text. This is enforced by `found_rule_ids()` filtering the reply's IDs against the passages list.

**How enforced:** The function uses a set of rule IDs from the passages parameter. Any ID in the reply that's not in this set is discarded. The handler only builds citations from this filtered list.

### G2: Score accuracy
Scores must reflect true similarity and stay between 0 and 1. The formula `1 - cosine_distance` is used, and results are clamped with `max(0, min(1, score))` to handle any edge cases in Chroma's distance calculation.

**How enforced:** The search function applies clamping to every score before returning passages. Tests check that all scores are within [0, 1].

### G3: Complete rule text without overlap
Each rule's text must include all its content but stop before the next rule's heading, so no rule accidentally includes another rule's guidance. Section headings between rules are skipped.

**How enforced:** The splitting function finds all rule headings, extracts text between consecutive headings, and strips whitespace. The test verifies FIN-001 contains its own limit ("2,500") but not the next rule's ID ("FIN-003").

## Changes Made

Three functions are implemented in existing files:
1. `split_into_rules()` in `build_index.py`
2. `search()` in `handbook_search.py`
3. `found_rule_ids()` in `handbook_search.py`

No other files are modified. The given helpers (`embed_question()`, `open_collection()`, `embed_passages()`, `build_index()`) and all UI/server code remain unchanged.

## Success Criteria

The module is complete when:
1. All tests in `tests/test_module2.py` pass (the live test is skipped by default)
2. `uv run build_index.py` outputs "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (and only rules the reply actually mentions)
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. `uv run check.py` passes all checks (linting, type hints, format)
