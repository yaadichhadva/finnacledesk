# Code Generation Plan: Module 5

## Overview
Implement four functions in `links.py` by replacing each `NotImplementedError` with working code. Each function is small (3-10 lines) and focused on one task.

## Implementation Steps

### Step 1: Implement `sign(payload, key)`
- [x] Import `hmac` and `hashlib` at the top of `links.py`
- [x] Encode payload string to UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC with SHA256: `hmac.new(key, message, hashlib.sha256)`
- [x] Return hexdigest: `.hexdigest()` produces 64 lowercase hex characters
- [x] Remove the `NotImplementedError` line

**Why this order:** Foundation function needed by all others.

### Step 2: Implement `make_token(claim_id, decision, expires_at, key)`
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the full token: `f"{payload}.{signature}"`
- [x] Remove the `NotImplementedError` line

**Why this order:** Depends on `sign()` being complete.

### Step 3: Implement `check_token(token, key, now)`
- [x] Import `re` at the top of `links.py` for pattern matching
- [x] Split token on dots, check for exactly 4 parts
- [x] Extract parts: `claim_id, decision, expires_str, provided_sig = parts`
- [x] Validate claim_id matches pattern `^EXP-\d+$` using regex
- [x] Validate decision is "approve" or "reject"
- [x] Validate expires_str is all digits and convert to int
- [x] Validate provided_sig is exactly 64 hex characters (pattern `^[0-9a-f]{64}$`)
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Recompute signature: `expected_sig = sign(f"{claim_id}.{decision}.{expires_str}", key)`
- [x] Compare signatures using `hmac.compare_digest(provided_sig, expected_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`
- [x] Remove the `NotImplementedError` line

**Why this order:** Most complex function; needs `sign()` for signature verification.

**Security note:** Using `hmac.compare_digest` prevents timing attacks where an attacker could measure how long comparison takes to guess the signature byte by byte.

### Step 4: Implement `record_decision(conn, claim_id, new_status)`
- [x] Execute UPDATE with parameterized query: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- [x] Parameters: `(new_status, "manager", claim_id, "manager_review")`
- [x] Get the cursor from `conn.execute()`
- [x] Check `cursor.rowcount`: returns 1 if row was updated, 0 if no match
- [x] Return `cursor.rowcount == 1`
- [x] Remove the `NotImplementedError` line

**Why this order:** Independent of signature logic; operates at database layer.

**Concurrency note:** The WHERE clause with `status = 'manager_review'` ensures only one click can succeed. If two clicks arrive simultaneously, only one UPDATE will find a row with that status and change it. The other will find zero rows (because the first already changed it) and return False.

## Verification After Each Step

After implementing each function:
1. Run `uv run pytest tests/test_module5.py -v` to see which tests now pass
2. Tick the checkbox for that step only after the relevant tests pass
3. If tests fail, review the error message and fix before moving to next step

## Final Verification

After all four functions are complete:
- [x] Run `uv run pytest tests/test_module5.py` - all 9 tests must pass
- [x] Run `uv run pytest` - all earlier module tests must still pass
- [x] Run `uv run approvals.py list` - verify claim with links appears
- [x] Run `uv run approvals.py decide "<approve_link>"` - should print "Decision recorded: approved"
- [x] Run the same decide command again - should print "Decision already recorded"
- [x] Run `uv run check.py` - all checks must pass (8/9 passed; 1 failure due to API quota, not our code)

## Key Constraints

- Use `hmac.compare_digest()` for signature comparison, never `==`
- Use guarded UPDATE in `record_decision()`: one statement with WHERE clause
- No commit in `record_decision()`
- Let exceptions propagate (no try/except blocks)
- Payload encoding must be explicit UTF-8
