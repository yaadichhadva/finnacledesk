# Execution Plan: Module 5

## Files to Change

### `links.py` (modify)
Fill in four empty functions that currently raise `NotImplementedError`:
1. `sign(payload, key)` - compute HMAC-SHA256 signature
2. `make_token(claim_id, decision, expires_at, key)` - assemble signed token
3. `check_token(token, key, now)` - validate token structure, signature, and expiry
4. `record_decision(conn, claim_id, new_status)` - atomic database update

No other application files will be modified. The given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`) remain unchanged.

## Implementation Order

### Step 1: Implement `sign()`
This is the foundation. It computes the HMAC-SHA256 signature using Python's `hmac` and `hashlib` modules:
- Encode the payload string as UTF-8 bytes
- Create HMAC with SHA256 digest
- Return the hexdigest (64 lowercase hex characters)

**Why first:** The other functions depend on this for making and verifying signatures.

### Step 2: Implement `make_token()`
Straightforward assembly:
- Join claim_id, decision, and expires_at with dots
- Call `sign()` on that payload
- Append the signature as the fourth part

**Why second:** Needed to test token creation before validation logic.

### Step 3: Implement `check_token()`
Most complex function with multiple validation steps:
- Parse the token (split on dots, expect exactly 4 parts)
- Validate each part's format (claim ID pattern, decision value, expiry digits, signature length)
- Recompute signature and compare with `hmac.compare_digest`
- Check expiry (now >= expires_at means expired)
- Return appropriate tuple based on outcome

**Why third:** This validates tokens made by step 2.

### Step 4: Implement `record_decision()`
Database operation with race-condition protection:
- Execute UPDATE with WHERE clause limiting to `status = 'manager_review'`
- Check row count (1 = first click, 0 = already decided or not waiting)
- Return boolean indicating whether update succeeded
- No commit, no exception handling

**Why last:** This is independent of the signature logic and operates at the database layer.

## Tests to Write

No new test files needed. All verification uses the locked tests in `tests/test_module5.py`:
- `test_the_signature_is_hmac_sha256_in_hex` - validates `sign()`
- `test_a_good_link_works` - validates `make_token()` and `check_token()` happy path
- `test_a_changed_letter_is_refused` - validates signature verification
- `test_a_link_signed_with_another_key_is_refused` - validates key validation
- `test_a_badly_formed_token_is_refused` - validates format checking
- `test_an_expired_link_is_refused` - validates expiry logic
- `test_the_first_click_records_the_decision` - validates `record_decision()` first click
- `test_a_second_click_changes_nothing` - validates race-condition protection
- `test_a_claim_that_is_not_waiting_is_never_changed` - validates status guard

## Integration Testing

After unit tests pass, verify through the terminal commands:
1. `uv run approvals.py list` - should show waiting claims with links
2. `uv run approvals.py decide "<link>"` - should record decision
3. Run the same decide command again - should report "already recorded"
4. `uv run check.py` - should pass all checks

## What We Will Not Do

- Change any file other than `links.py`
- Add logging or print statements
- Access or display the secret key
- Add defensive exception handling (errors must propagate)
- Implement key rotation or multiple keys
- Add link revocation mechanisms
- Create custom test files (the locked tests are sufficient)
