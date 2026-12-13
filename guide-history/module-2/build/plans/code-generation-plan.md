# Code Generation Plan: Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Extract rule_id (group 1) and title (group 2) from each match
- [x] For each rule, capture text from end of its heading to start of next heading (or end of document)
- [x] Strip whitespace from each rule's text
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: rule_id, title, text, full_content
- [x] Verify: Returns 12 rules for the saved handbook

**Why this works:** The regex pattern finds headings like "### **FIN-001 Meals**". Using `finditer()` gives us the position of each heading, so we can slice the text between consecutive headings. This naturally stops each rule before the next one starts.

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results from the query response (ids, distances, metadatas)
- [x] For each result, build a passage dict with:
  - rule_id, title, text, source from metadata (use .get() with empty string default)
  - score = max(0, min(1, 1 - distance)) to clamp to [0, 1]
- [x] Return the list of passages (already sorted best-first by Chroma)
- [x] Verify: Returns passages with all required fields and scores in [0, 1]

**Why this works:** Chroma's `query()` returns results sorted by distance (closest first). Cosine distance is 0 for identical vectors, so `1 - distance` gives higher scores for better matches. Clamping handles any numerical edge cases.

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Find all rule IDs in reply using `RULE_ID.findall(reply)`
- [x] Filter to keep only IDs that are in the passages set
- [x] Remove duplicates while preserving order (use dict.fromkeys() or manual loop)
- [x] Return the filtered list
- [x] Verify: Made-up IDs like FIN-099 are filtered out

**Why this works:** The RULE_ID pattern matches properly formatted IDs. By checking against the passages set, we ensure only IDs that the search actually found make it through. Using dict.fromkeys() or a seen-set preserves first-occurrence order while removing duplicates.

## Step 4: Run all tests
- [x] Run `uv run pytest tests/test_module2.py -v`
- [x] Verify all tests pass (live test skipped)
- [x] Check test output for any warnings

## Step 5: Build the index
- [x] Run `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that chroma_data/ directory is created

## Step 6: Test with real queries
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in citations
- [x] Verify only rules mentioned in reply appear as sources
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations

## Step 7: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass (linting, formatting, type hints)
- [x] Fix any issues reported

## Notes

- Each step builds on the previous one: can't search without splitting first, can't filter IDs without search results
- Use the given helpers (`RULE_ID_PATTERN`, `embed_question()`, `open_collection()`, `RULE_ID`) exactly as provided
- Empty results are valid: `search()` returns empty list if no matches, `found_rule_ids()` returns empty list if no IDs found
- Defensive coding: use `.get()` for metadata access, clamp scores, preserve order
