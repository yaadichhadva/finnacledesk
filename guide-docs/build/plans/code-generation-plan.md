# Code Generation Plan: Module 3a

## Steps

### Step 1: Create the empty Pydantic input model
- [x] Add `GetMyExpenseClaimsInput` class that inherits from `BaseModel`
- [x] Add a docstring: "No inputs: the tool reads who is asking from the request's meta."
- [x] Leave the class body empty (no fields) - this enforces zero inputs so the AI model cannot specify an employee ID

**Why:** Pydantic validates the tool's arguments. An empty model means the tool accepts no arguments, which is the core security requirement.

### Step 2: Write the tool's docstring
- [x] Write a comprehensive docstring for the AI model that describes:
  - What the tool does (returns the asker's expense claims)
  - That it takes no input
  - What it returns: a JSON list of claims, newest first
  - Each field in a claim and its format: claim_id (string), employee_id (string), expense_date (YYYY-MM-DD string), vendor (string), category (string), amount (integer in rupees), status (string), decided_by (string, may be empty), submitted_on (YYYY-MM-DD string)

**Why:** The AI model reads this docstring to understand when to call the tool and how to interpret its results. Clear descriptions help the model make good decisions.

### Step 3: Declare the tool function signature
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Note: The function takes only `ctx` (the FastMCP context), no other parameters

**Why:** The `@mcp.tool()` decorator registers the function as an MCP tool. The `Context` parameter gives us access to the request metadata where the asker_id lives.

### Step 4: Read and validate the asker from context
- [x] Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)` to read the asker
- [x] Check `if not asker_id:` and raise `ValueError("Missing asker: the request's meta must include asker_id")`
- [x] Log to stderr: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** The asker comes from the system (mcp_runtime.py sets it), not from the AI model. If it's missing, that's a configuration error. We use `getattr()` because `meta` is an object, not a dictionary.

### Step 5: Validate the CSV file exists
- [x] Import `Path` from `pathlib` at the top of the file
- [x] Define the CSV path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Check `if not csv_path.exists():` and raise `FileNotFoundError(f"Claims data not found: {csv_path}")`

**Why:** A missing CSV is a deployment problem, not a "no results" case. A clear error helps developers diagnose issues quickly.

### Step 6: Read and filter the CSV
- [x] Import `csv` at the top of the file
- [x] Open the CSV with UTF-8 encoding: `with open(csv_path, encoding="utf-8") as f:`
- [x] Create a DictReader: `reader = csv.DictReader(f)`
- [x] Filter rows: `claims = [row for row in reader if row.get("employee_id") == asker_id]`
- [x] Wrap in try/except to catch CSV errors: log to stderr if a row is malformed and skip it

**Why:** We filter by employee_id to return only the asker's claims. DictReader gives us a dictionary per row, making it easy to filter and convert to JSON. Exception handling makes the tool resilient to bad data.

### Step 7: Convert amounts to integers
- [x] For each claim in the list, convert the amount field: `claim["amount"] = int(claim["amount"])`
- [x] Wrap in try/except: if conversion fails, log to stderr and skip that claim

**Why:** Amounts should be numbers (not strings) so the AI model can reason about them. The CSV has whole numbers like "4200", so we convert to int.

### Step 8: Sort claims newest first
- [x] Sort by submitted_on descending: `claims.sort(key=lambda c: c["submitted_on"], reverse=True)`

**Why:** Employees want to see their most recent claims first. The submitted_on field is in YYYY-MM-DD format, which sorts correctly as strings.

### Step 9: Return as JSON
- [x] Return `json.dumps(claims, ensure_ascii=False)`

**Why:** MCP tools return strings. We use `ensure_ascii=False` to preserve Unicode characters in vendor names or categories.

### Step 10: Run the tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all tests pass
- [x] Run `uv run tools_check.py --as E017` and verify it lists EXP-0033 only
- [x] Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027
- [x] Run `uv run check.py` and verify every line passes

**Why:** These are the success criteria. If any test fails, fix the code before marking this step complete.
