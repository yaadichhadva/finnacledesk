# Requirements Verification Questions: Module 3a

## Q1: What should the tool return when an employee has no claims in the CSV?

A. Return an error message saying "No claims found"  
B. Return an empty JSON list `[]`  
C. Return `null`  
D. Other (please describe)

**Recommended:** B - Return an empty JSON list `[]`  
**Reason:** The test `test_an_unknown_employee_gets_no_claims` expects `[]`, and an empty list is the natural representation of "zero results" in JSON.

[Answer]: B - Return an empty JSON list `[]`  

---

## Q2: Should the tool validate that the CSV file exists, or assume it's always present?

A. Check if the file exists and raise a clear error if missing  
B. Let Python's file operations raise their default error  
C. Return an empty list if the file is missing  
D. Other (please describe)

**Recommended:** A - Check if the file exists and raise a clear error if missing  
**Reason:** A missing data file is a configuration problem, not a "no results" case. A clear error helps diagnose deployment issues.

[Answer]:  A - Check if the file exists and raise a clear error if missing  

---

## Q3: How should the tool handle malformed CSV rows (missing fields, wrong data types)?

A. Skip the malformed row silently and log to stderr  
B. Fail the entire request with an error  
C. Return the row with `None` for missing fields  
D. Other (please describe)

**Recommended:** A - Skip the malformed row silently and log to stderr  
**Reason:** One bad row shouldn't break the tool. The employee still sees their valid claims. Logging to stderr alerts developers without exposing internals to the AI model.

[Answer]:  A - Skip the malformed row silently and log to stderr  

---

## Q4: Should dates in the CSV be validated as proper YYYY-MM-DD format?

A. Yes, reject rows with invalid dates  
B. No, return whatever is in the CSV  
C. Parse and reformat dates to ensure YYYY-MM-DD  
D. Other (please describe)

**Recommended:** B - No, return whatever is in the CSV  
**Reason:** The CSV is controlled data (not user input), and the tests expect dates as-is. Adding validation is unnecessary complexity for this module.

[Answer]: YYYY-MM-DD, as in the file.

---

## Q5: Should amounts be returned as numbers or strings?

A. Numbers (integers or floats)  
B. Strings (exactly as in CSV, e.g. "4200")  
C. Numbers, but mention they represent rupees in the description  
D. Other (please describe)

**Recommended:** A - Numbers (integers or floats)  
**Reason:** Amounts are numeric data. The AI model can reason about them better as numbers. The tool's description will state they're in rupees.

[Answer]: As whole numbers, as they are in the file, with no ₹ sign

---

## Q6: What fields from the CSV should be included in each claim?

A. All fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on  
B. Only the fields the test checks: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on  
C. A minimal set: claim_id, expense_date, amount, status  
D. Other (please describe)

**Recommended:** A - All fields  
**Reason:** More data is more useful to the AI agent and the employee. Including decided_by might help answer "who approved my claim?" questions later. It doesn't cost much to include everything.

[Answer]: Every column in data/expense_claims.csv.

---

## Assumptions

1. **CSV format is stable**: The CSV has a header row and uses commas as delimiters. The file encoding is UTF-8.

2. **No pagination needed**: An employee typically has few claims (the test data shows 1-2 per employee), so returning all claims in one response is acceptable.

3. **Sort order "newest first"**: This means sorted by `submitted_on` in descending order (most recent date first), which is what employees want to see.

4. **The employee_id column is the join key**: We filter `expense_claims.csv` where `employee_id` matches the `asker_id` from the request meta.

5. **Empty fields in CSV**: If `decided_by` is empty (pending claims), it appears as an empty string in the CSV and should be returned as an empty string in JSON.
