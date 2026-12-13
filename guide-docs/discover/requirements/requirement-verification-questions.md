# Requirement Verification Questions - Module 4

## Question 1: Duplicate detection - normalization details
When comparing vendors for duplicates, should we:
- **A. Strip leading/trailing spaces only** (e.g., " Cafe Aroma " becomes "Cafe Aroma")
- **B. Collapse all internal whitespace to single spaces** (e.g., "Cafe  Aroma" becomes "Cafe Aroma") ✓ Recommended
- **C. Remove all whitespace entirely** (e.g., "Cafe Aroma" becomes "CafeAroma")
- **D. Other (please describe)**

**Why B:** The test shows `"Cafe  Aroma "` matching `"CAFE AROMA"`, which suggests collapsing multiple spaces to one, then comparing case-insensitively.

[Answer]: B

## Question 2: Date comparison - which comparison wins?
When a claim fails both FIN-003 (deadline) and FIN-008 (duplicate), which decided_by value should we return?
- **A. FIN-003** (deadline check came first chronologically)
- **B. FIN-008** (duplicate is more serious) ✓ Recommended
- **C. Either is acceptable**
- **D. Other (please describe)**

**Why B:** The test `test_a_duplicate_wins_over_the_deadline` explicitly checks this: when both fail, FIN-008 should be the decided_by value.

[Answer]: B

## Question 3: Meal limit check - what if the grade has no entry?
When the employee's grade is not in the meal_limit dictionary (e.g., grade "4" or ""):
- **A. Refuse the claim (FIN-001)**
- **B. Send to manager_review** ✓ Recommended
- **C. Treat as unlimited**
- **D. Other (please describe)**

**Why B:** The requirement says "anything not clearly fine goes to manager_review, never to approved". A missing grade isn't clearly fine, and the test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this.

[Answer]: B

## Question 4: Check structure - what details go in "checked"?
For each check's "checked" field, should we show:
- **A. Only the rule parameter (e.g., "1500.0")**
- **B. Both values being compared** (e.g., "1200 <= 2500") ✓ Recommended
- **C. A full sentence** (e.g., "Amount 1200 is at or under the meal limit 2500 for grade 3")
- **D. Other (please describe)**

**Why B:** The test `test_each_check_says_what_was_compared` requires the "checked" field to exist and be meaningful. Showing both values (the claim's value and the rule's threshold) makes the decision auditable.

[Answer]: B

## Question 5: Return value when all rules pass
When all three rules pass, the decision is "approved" with decided_by:
- **A. "FIN-001,FIN-003,FIN-008"** (list all three)
- **B. "AUTO-001"** ✓ Recommended (from the test)
- **C. Leave decided_by empty**
- **D. Other (please describe)**

**Why B:** The test `test_a_claim_that_passes_all_three_rules_is_approved` expects `decided_by` to be `"AUTO-001"`. This makes sense because AUTO-001 is the automatic approval rule that relies on the three checks all passing.

[Answer]: B

## Question 6: Date parsing - are dates always valid?
The expense_date arrives as a string "YYYY-MM-DD". Should we:
- **A. Assume it's always valid and use date.fromisoformat()** ✓ Recommended
- **B. Add error handling for invalid dates**
- **C. Other (please describe)**

**Why A:** The function's docstring says dates arrive as "YYYY-MM-DD" and the tests all use valid dates. Since this is called by `claim_decision.py` which has already validated the data, we can trust the format.

[Answer]: A

## Assumptions

1. **The rules dictionary is always well-formed:** It will always have "meal_limit" (a dict) and "max_age_days" (an int).

2. **Earlier claims list structure:** Each item has "vendor" (string) and "expense_date" (string in "YYYY-MM-DD" format).

3. **Amount is always a number:** The claim's "amount" field is already a float or int, not a string.

4. **Grade is a string:** Even numeric grades like "3" arrive as strings, and an unknown grade is an empty string "".

5. **Order of checks matters for the audit trail:** We'll return checks in the order FIN-001, FIN-003, FIN-008 as shown in the test.

6. **A claim failing the meal limit goes to manager_review, not refused:** Only deadline (FIN-003) and duplicate (FIN-008) result in "refused". Being over the meal limit means a manager needs to review it, not that it's automatically rejected.
