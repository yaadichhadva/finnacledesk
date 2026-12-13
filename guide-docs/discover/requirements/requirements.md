# Requirements: Module 3a - Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims as JSON, sorted newest first. The tool must enforce security: an employee sees only their claims, never another employee's, because the tool learns who is asking from the system (the request's `_meta`), not from the AI model.

## Functional Requirements

**FR1: Return the asker's claims**  
The tool reads the `asker_id` from `ctx.request_context.meta` using `getattr()`. It filters `data/expense_claims.csv` to rows where `employee_id` matches the `asker_id`, and returns those claims as a JSON list.

**FR2: Sort newest first**  
Claims are sorted by `submitted_on` in descending order (most recent date first).

**FR3: Include all CSV fields**  
Each claim in the response includes every column from `expense_claims.csv`: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates remain as YYYY-MM-DD strings. Amounts are returned as whole numbers (integers). Empty fields (like `decided_by` for pending claims) are returned as empty strings.

**FR4: Zero inputs**  
The tool accepts no inputs at all. A Pydantic model with no fields validates this. The AI model has no way to specify an employee ID.

**FR5: Return empty list when no claims exist**  
If the asker has no claims in the CSV, or if the `asker_id` doesn't match any `employee_id`, return an empty JSON list `[]`.

**FR6: Clear tool description**  
The tool's docstring (visible to the AI model) states: what the tool returns, each field and its data type (dates as YYYY-MM-DD, amounts in rupees as integers), and that it takes no input.

## Guardrails

**G1: Asker from system only**  
The tool reads `asker_id` from `ctx.request_context.meta`, which the desk sets in `mcp_runtime.py`. The AI model writes the tool's arguments, so the tool gives it no input to name an employee. This enforces the core security rule: an employee cannot see another employee's claims by asking cleverly.

**G2: Refuse calls with no asker**  
If `asker_id` is `None` (no asker in the request's `_meta`), the tool raises an error with a message stating that the asker is missing. This catches misconfigured calls during development.

**G3: Validate CSV file exists**  
If `data/expense_claims.csv` is missing, raise a clear error. A missing file is a deployment problem, not a "no results" case.

**G4: Resilience to malformed rows**  
If a CSV row is malformed (missing fields, unparseable), skip that row and log a warning to stderr. The tool returns the valid claims. This prevents one bad row from breaking the entire request.

**G5: Log to stderr only**  
All logging goes to stderr. The MCP server uses stdout for the protocol, so a print to stdout breaks the connection.

## How Each Requirement Will Be Tested

**FR1-FR3, FR5:** `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` check that E017 sees only EXP-0033 and E012 sees EXP-0031 and EXP-0027 in newest-first order. `test_each_claim_has_the_described_fields` verifies all fields are present and dates are YYYY-MM-DD. `test_an_unknown_employee_gets_no_claims` checks that E999 gets `[]`.

**FR4:** `test_the_tool_takes_no_inputs` reads the tool's input schema from the MCP server and asserts it has no properties.

**FR6:** Manual review of the docstring in code review.

**G1:** Enforced by FR4 (no inputs) and by reading `asker_id` from `ctx.request_context.meta`. Tested by all functional tests that pass the asker through `meta`.

**G2:** `test_a_call_with_no_asker_is_refused` calls the tool with no `meta` and checks that `result.isError` is true and the error message mentions "asker".

**G3-G5:** Manual testing during development. G4 and G5 are code review checks (logging to stderr, exception handling for bad rows). G3 will be checked by temporarily renaming the CSV file.
