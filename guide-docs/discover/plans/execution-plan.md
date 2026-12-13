# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Change type:** Add new code (tool declaration)

**What:** Add the `get_my_expense_claims` tool after the `search_handbook` tool, in the section marked for Module 3a.

**Why:** This is the MCP server file where all tools are registered. The existing `search_handbook` tool shows the pattern for how to declare a tool, read the asker from context, validate inputs with Pydantic, and return JSON.

**What gets added:**
- An empty Pydantic model `GetMyExpenseClaimsInput` with no fields (enforces zero inputs)
- The `@mcp.tool()` decorated function `get_my_expense_claims` with signature `(ctx: Context) -> str`
- Inside the function: read `asker_id` from meta, validate it's present, read and parse the CSV, filter by employee_id, sort by submitted_on descending, return as JSON string

## Tests to Write

No new test files needed. The locked test file `tests/test_module3a.py` already has all the tests:
- Tool exists in the MCP server
- Tool returns only the asker's claims
- Claims are sorted newest first
- Each claim has all required fields
- Tool accepts no inputs (schema check)
- Tool refuses calls with no asker
- Unknown employees get empty list

These tests will pass once the tool is implemented correctly.

## What We Will NOT Do

**Not adding:** A CSV parsing library. We'll use Python's built-in `csv.DictReader` because the CSV is simple (9 columns, stable format, UTF-8).

**Not adding:** Data validation beyond checking the file exists and the asker is present. The CSV is controlled data, not user input, so we trust its format (dates are YYYY-MM-DD, amounts are integers).

**Not adding:** Caching or performance optimization. An employee has 1-2 claims typically, and reading a 6-row CSV file is fast enough for this module.

**Not adding:** Any changes to other files. The desk (`handler.py`), the runtime (`mcp_runtime.py`), and the tests are given and work as-is.

**Not building:** The agent that decides when to call this tool. That's Module 3b. This module only adds the tool to the server; it won't be called from the chat page until 3b is done.

## Work Estimation

One unit of work: add the tool function to `server.py` (about 40 lines of code including the Pydantic model, docstring, error handling, CSV reading, filtering, and sorting).
