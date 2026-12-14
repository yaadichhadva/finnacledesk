# Execution Plan - Module 4

## Files to Change

### 1. `claim_rules.py`
**What:** Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of three rules: FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate).

**Why:** This is the only file that changes in Module 4. The function signature and docstring are already defined and correct.

**How:**
1. Parse the expense_date string to a date object
2. Build a set of normalized (vendor, date) pairs from earlier_claims for O(1) duplicate lookup
3. Check FIN-001: look up the grade in rules["meal_limit"], mark passed if amount <= limit
4. Check FIN-003: calculate days_old = (today - expense_date).days, mark passed if days_old <= max_age_days
5. Check FIN-008: normalize this claim's vendor, check if (normalized_vendor, expense_date) is in the duplicate set
6. Determine decision and decided_by based on which checks passed
7. Return the result dict with decision, decided_by, and the three checks

## Files Not Changing

- `claim_decision.py` - already calls decide_claim() correctly
- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py` - given files
- `tests/test_module4.py` - locked test file
- `data/rule_card.csv`, `data/employees.csv` - data files

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module4.py` - must pass all 11 tests
2. **Full test suite:** `uv run pytest` - must pass all tests including earlier modules
3. **Integration test:** 
   - `uv run ask.py --receipt receipts/RC-14.png --as E012` (read receipt)
   - `uv run ask.py "Yes, file it" --as E012` (confirm and file)
   - Expected: "Approved automatically (AUTO-001)"
4. **Code quality:** `uv run check.py` - must pass all checks

## What We Will Not Do

- Change any file other than `claim_rules.py`
- Add AI calls, file access, or database queries to `decide_claim()`
- Modify the locked test file `tests/test_module4.py`
- Add validation for malformed inputs (the function assumes valid data from `claim_decision.py`)
- Add extra features like logging, caching, or configuration (keep it simple and pure)
