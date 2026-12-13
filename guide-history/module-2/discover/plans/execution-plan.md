# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py` - implement `split_into_rules()`
**What changes:** Fill the function that splits cleaned handbook text into 12 rule passages.
**Why:** This extracts individual rules so each can be embedded and searched separately.
**Dependencies:** Uses the given `RULE_ID_PATTERN` to find rule headings.

### 2. `handbook_search.py` - implement `search()`
**What changes:** Fill the function that finds the TOP_K closest passages to a question.
**Why:** This is the core RAG retrieval step that finds relevant handbook rules.
**Dependencies:** Calls the given `embed_question()` and `open_collection()`.

### 3. `handbook_search.py` - implement `found_rule_ids()`
**What changes:** Fill the function that extracts rule IDs from Gemini's reply and filters them against the search results.
**Why:** This prevents hallucinated rule IDs from appearing as sources.
**Dependencies:** Uses the given `RULE_ID` pattern to find IDs in text.

## Tests to Write

No new test files. The module uses the locked test file `tests/test_module2.py`, which covers:
- Splitting the handbook into 12 rules with correct structure
- Searching with a fake embedder and index
- Filtering out made-up rule IDs
- Full handler integration with mocked search

The live test (requires GEMINI_API_KEY and real index) is marked with `@pytest.mark.live` and skipped by default.

## What Will NOT Change

- **Build infrastructure:** The download, cleaning, embedding (`embed_passages()`), and index storage (`build_index()`) in `build_index.py` remain unchanged.
- **Search infrastructure:** `open_collection()` and `embed_question()` in `handbook_search.py` remain unchanged.
- **Handler logic:** `handler.py` already calls these functions correctly; no changes needed.
- **Server and UI:** `main.py` and `ui/` remain unchanged.
- **Locked tests:** `tests/test_module2.py` is not modified.
- **Dependencies:** `chromadb` stays at version 1.5.9 as pinned in the project.

## Order of Implementation

1. **First:** `split_into_rules()` - Parse the handbook structure
2. **Second:** `search()` - Query the index with embeddings  
3. **Third:** `found_rule_ids()` - Filter reply citations

This order follows the data flow: build the index → search it → filter the results.

## Verification Steps

After implementation:
1. Run `uv run pytest tests/test_module2.py` - all tests pass
2. Run `uv run build_index.py` - outputs "Rules indexed: 12"
3. Run `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
4. Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - no citation for FIN-099
5. Run `uv run check.py` - all checks pass
