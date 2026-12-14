# Code Generation Plan - Module 4

## Implementation Steps

### Step 1: Parse the expense date
- [x] Convert `claim["expense_date"]` from string "YYYY-MM-DD" to `datetime.date` using `date.fromisoformat()`
- [x] Store as `expense_date` variable for use in deadline check

### Step 2: Build the duplicate detection set
- [x] Create an empty set `seen_claims`
- [x] Loop through `earlier_claims`
- [x] For each earlier claim, normalize the vendor: `" ".join(vendor.split()).upper()` (collapse spaces, uppercase)
- [x] Parse the earlier claim's expense_date string to a date object
- [x] Add tuple `(normalized_vendor, expense_date)` to the set

### Step 3: Implement FIN-001 meal limit check
- [x] Get `rules["meal_limit"]` dictionary
- [x] Look up `claim["grade"]` in the meal_limit dict
- [x] If grade not found, set `limit = None` and `fin001_passed = False`
- [x] If grade found, get the limit and check if `claim["amount"] <= limit`
- [x] Create check dict: `{"rule_id": "FIN-001", "name": "Meal expense limit", "checked": "<amount> <= <limit> for grade <grade>" or "no limit for grade <grade>", "passed": fin001_passed}`
- [x] Add to checks list

### Step 4: Implement FIN-003 deadline check
- [x] Calculate `days_old = (today - expense_date).days`
- [x] Get `max_age_days = rules["max_age_days"]`
- [x] Check if `days_old <= max_age_days`
- [x] Create check dict: `{"rule_id": "FIN-003", "name": "Expense date within deadline", "checked": "<days_old> days old <= <max_age_days> days", "passed": <boolean>}`
- [x] Add to checks list

### Step 5: Implement FIN-008 duplicate check
- [x] Normalize this claim's vendor the same way: `" ".join(claim["vendor"].split()).upper()`
- [x] Create lookup key: `(normalized_vendor, expense_date)`
- [x] Check if key is in `seen_claims` set
- [x] Create check dict: `{"rule_id": "FIN-008", "name": "Not a duplicate claim", "checked": "vendor '<normalized>' on <expense_date>" + (" is a duplicate" if duplicate else " is unique"), "passed": not is_duplicate}`
- [x] Add to checks list

### Step 6: Determine the decision and decided_by
- [x] If FIN-008 check failed (duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
- [x] Else if FIN-003 check failed (deadline): `decision = "refused"`, `decided_by = "FIN-003"`
- [x] Else if all three checks passed: `decision = "approved"`, `decided_by = "AUTO-001"`
- [x] Else (FIN-001 failed or any other issue): `decision = "manager_review"`, `decided_by = ""`

### Step 7: Return the result
- [x] Return dict with keys: `"decision"`, `"decided_by"`, `"checks"` (list of three check dicts)

## Code Style Notes
- Use clear variable names: `expense_date`, `days_old`, `normalized_vendor`, `is_duplicate`
- Keep the logic straightforward - no clever tricks, just clear if/else conditions
- Format the "checked" strings to be human-readable for audit trail
- Maintain the check order: FIN-001, FIN-003, FIN-008 (as tests expect)
