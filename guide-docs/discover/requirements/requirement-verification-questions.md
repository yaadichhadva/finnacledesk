# Requirement Verification Questions: Module 2

## Question 1: Rule text boundaries
When splitting the handbook, each rule's text should run from the end of its heading to the start of the next heading. If the handbook has content between rules (like section headings such as "## Expense rules"), should that content be:

A. Included in the previous rule's text  
B. Skipped entirely (not part of any rule)  
C. Treated as a separate passage with no rule ID  
D. Other (please describe)

**Recommended:** B. Skipped entirely  
**Reason:** The tests expect exactly 12 rules (the 12 rule IDs in the handbook), and section headings like "## Expense rules" aren't part of any specific rule's guidance.

[Answer]: B, skipped entirely

---

## Question 2: Score clamping
The score formula is "1 minus cosine distance". Cosine distance from Chroma should be between 0 and 2 (since it's derived from cosine similarity between -1 and 1). Should scores be:

A. Clamped to [0, 1] using max(0, min(1, score))  
B. Left as-is, trusting Chroma always returns valid distances  
C. Raised as an error if outside [0, 1]  
D. Other (please describe)

**Recommended:** A. Clamped to [0, 1]  
**Reason:** The requirement says "kept between 0 and 1", and clamping is defensive against any edge cases in Chroma's distance calculation.

[Answer]: A Clamped to [0, 1] 

---

## Question 3: Rule ID matching in replies
When extracting rule IDs from Gemini's reply to check which ones to cite, the pattern will match IDs like "FIN-001". If the reply says something informal like "fin-001" (lowercase) or "FIN-1" (missing leading zeros), should:

A. Match case-insensitively and normalize to uppercase  
B. Match exactly as the pattern defines (case-sensitive, three digits)  
C. Try to fix common variations (lowercase, missing zeros)  
D. Other (please describe)

**Recommended:** B. Match exactly as the pattern defines  
**Reason:** The RULE_ID pattern is `\b[A-Z]+-\d{3}\b` (uppercase, three digits). Gemini should return properly formatted IDs; matching variations risks false positives.

[Answer]: Match exactly as the pattern defines 

---

## Question 4: Empty or no results handling
If the handbook search finds no matching passages (empty collection or all distances too large), should the search function:

A. Return an empty list  
B. Return the best match even if its score is very low  
C. Raise an exception  
D. Other (please describe)

**Recommended:** A. Return an empty list  
**Reason:** `handler.py` already checks `if passages:` and falls back to the non-handbook system instruction, so an empty list is the natural way to signal "no matches found".

[Answer]: A. Return an empty list

---

## Question 5: Passage field completeness
The search should return passages with rule_id, title, text, source (from metadata) and score. If a passage's metadata is somehow incomplete (missing title or text), should:

A. Skip that passage entirely  
B. Use empty strings for missing fields  
C. Raise an exception to flag the index as corrupt  
D. Other (please describe)

**Recommended:** B. Use empty strings for missing fields  
**Reason:** The tests expect all passages to have these fields; using empty strings keeps the structure consistent and lets the system continue working even if one passage has bad metadata.

[Answer]: B. Use empty strings for missing fields  

---

## Assumptions

1. **The handbook format is stable:** Each rule starts with a heading matching `### **RULE-ID Title**` (the pattern given), and there are exactly 12 such headings in the saved handbook.

2. **Chroma query returns sorted results:** Chroma's `query()` method with `n_results=TOP_K` returns results best-first by distance, so I don't need to re-sort them.

3. **Rule IDs in replies appear in context:** When `found_rule_ids()` looks for IDs in the reply, it searches the entire reply text. The order returned is the order they first appear in the reply (left to right), not the order of their scores.

4. **The embedder and collection work as given:** `embed_question()` and `open_collection()` are correct and tested; I call them without modification.

5. **One passage per rule, no duplicates:** Each rule ID appears exactly once in the handbook, so the index has one passage per rule, and there are no duplicate rule IDs to handle.
