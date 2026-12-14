# Requirements: Module 4 - Deciding a Claim in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or flag for manager review a confirmed expense claim using three financial rules. The function must be pure Python with no AI calls, file access, or database queries, making it impossible to fool with manipulated receipt text.

## Functional Requirements

### FR1: Check meal limit by employee grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1500, ₹2000, and ₹2500 respectively. If the grade has no known limit (empty string or not in the rules), send to manager review. Claims exactly at the limit pass; one rupee over goes to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Check 30-day deadline (FIN-003)
The expense date must be at most `max_age_days` (30) calendar days old relative to `today`. An expense 30 days old passes; 31 days old is refused with decided_by "FIN-003". Dates are compared as `datetime.date` objects, never as strings.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Check for duplicates (FIN-008)
Refuse if an earlier claim has the same vendor and expense date. Vendors match ignoring case and collapsing multiple spaces to one (e.g., "Cafe  Aroma " equals "CAFE AROMA"). Build a set of normalized (vendor, date) pairs once from `earlier_claims` for O(1) lookup on each check.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Return decision with audit trail
Return a dict with:
- `decision`: "approved", "refused", or "manager_review"
- `decided_by`: "AUTO-001" if approved, "FIN-003" if late, "FIN-008" if duplicate, "" if manager review
- `checks`: list of three dicts, each with `rule_id`, `name`, `checked` (what was compared), and `passed` (boolean)

When both duplicate and deadline fail, FIN-008 wins (duplicates are checked last but take priority in the result).

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`, `test_each_check_says_what_was_compared`

## Guardrails

**G1: No side effects in decision logic**  
`decide_claim()` must be a pure function: no AI calls, no file reads, no database queries, no system clock access. Everything needed arrives as arguments. This prevents an attacker from manipulating external data to fool the decision.  
**Enforcement:** The function signature accepts only the claim dict, rules dict, earlier_claims list, and today date. No imports of `gemini_client`, file I/O modules, or database clients within the function. Tests run with no `.env` file, no database, and mocked dates.

**G2: Fail safe - anything unclear goes to a human**  
If a grade has no meal limit, the claim goes to manager review, never to approval. Same for any other ambiguity. Only claims that clearly pass all three rules get approved.  
**Enforcement:** The meal limit check explicitly handles missing grades by marking the check as failed and setting decision to "manager_review". The decision logic only sets "approved" when all three checks pass.

**G3: Code decides, not AI**  
The decision is made by comparing numbers and dates in code, which cannot be talked into changing its mind by text on a receipt saying "pre-approved" or "pay now".  
**Enforcement:** `decide_claim()` is in a separate module from `receipt_reader.py` and receives only structured data (amount as float, date as string), not the raw receipt text or AI analysis. Tests verify the decision by calling the function directly with known inputs.

## How Each Requirement Will Be Tested

1. **Unit tests in `tests/test_module4.py`** (locked, must pass as-is): 11 tests covering all three rules, edge cases (exactly at limit, 30 vs 31 days, duplicate detection), and the check structure.

2. **Integration test via `ask.py`**: File receipt RC-14.png as employee E012, confirm it, verify it's approved with "AUTO-001".

3. **Full test suite**: `uv run pytest` must pass all tests including earlier modules.

4. **Code quality**: `uv run check.py` must pass (type hints, style, no security issues).
