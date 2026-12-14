# Requirements: Signed Links and "First Click Wins"

## Goal
Implement four functions in `links.py` that allow managers to approve or reject claims through cryptographically signed links, ensuring links cannot be forged and decisions are recorded exactly once even under concurrent access.

## Functional Requirements

### FR1: Cryptographic Signature (sign)
Create an HMAC-SHA256 signature of a payload string using a secret key.
- Input: payload string, secret key (bytes)
- Output: 64 lowercase hexadecimal characters
- Uses Python's `hmac` and `hashlib` modules
- Payload is encoded as UTF-8 before hashing

**Test:** `test_the_signature_is_hmac_sha256_in_hex` verifies the exact signature for a known payload, checks different payloads produce different signatures, and validates the output is 64 hex characters.

### FR2: Token Generation (make_token)
Construct a signed token from claim details.
- Input: claim_id, decision ("approve" or "reject"), expires_at (integer timestamp), secret key
- Output: `claim_id.decision.expires_at.signature` (four parts separated by dots)
- Signature covers the first three parts joined with dots

**Test:** `test_a_good_link_works` verifies the token structure has exactly four dot-separated parts and starts with the claim ID.

### FR3: Token Validation (check_token)
Verify a token's authenticity and expiry status.
- Input: token string, secret key, current time (integer timestamp)
- Output: tuple of (outcome, claim_id, decision)
- Outcome is "invalid", "expired", or "ok"
- Returns ("invalid", "", "") for malformed tokens or signature mismatches
- Returns ("expired", claim_id, decision) when now >= expires_at
- Claim IDs must match pattern EXP-\d+ (EXP- followed by one or more digits)
- Decisions must be "approve" or "reject"
- Expiry must be numeric digits
- Signature must be exactly 64 hexadecimal characters
- Signature comparison uses `hmac.compare_digest` to prevent timing attacks

**Tests:**
- `test_a_good_link_works`: valid token returns ("ok", claim_id, decision)
- `test_a_changed_letter_is_refused`: any character change results in "invalid"
- `test_a_link_signed_with_another_key_is_refused`: wrong key produces "invalid"
- `test_a_badly_formed_token_is_refused`: malformed tokens return "invalid"
- `test_an_expired_link_is_refused`: tokens at or past expiry return "expired"

### FR4: Atomic Decision Recording (record_decision)
Record a manager's decision with "first click wins" semantics.
- Input: database connection, claim_id, new_status ("approved" or "rejected")
- Output: True if this was the first click, False otherwise
- Uses one SQL UPDATE with WHERE clause: `claim_id = ? AND status = 'manager_review'`
- Sets status to new_status and decided_by to 'manager'
- Row count determines if this was first (1 = first click, 0 = already decided)
- Does not commit; caller manages the transaction
- Database errors propagate to the caller for proper rollback

**Tests:**
- `test_the_first_click_records_the_decision`: first click returns True and updates the database
- `test_a_second_click_changes_nothing`: second click returns False, no change to status
- `test_a_claim_that_is_not_waiting_is_never_changed`: claims not in 'manager_review' are never modified

## Guardrails

### GR1: Forgery Prevention
Links cannot be forged or altered. The HMAC-SHA256 signature is computed with a secret key known only to the server. Any change to the claim ID, decision, or expiry breaks the signature, causing validation to fail.
- **Enforced by:** `check_token` recomputes the signature and uses `hmac.compare_digest` for constant-time comparison
- **Never:** Use `==` for signature comparison (vulnerable to timing attacks)

### GR2: Replay and Double-Click Prevention
Only the first decision counts. If a manager clicks Approve twice, or Approve then Reject, the second click changes nothing, even if both requests arrive simultaneously.
- **Enforced by:** `record_decision` uses a single UPDATE with `WHERE status = 'manager_review'` whose row count indicates whether the status was actually 'manager_review' before the update
- **Never:** Read the status first then write (race condition: two concurrent reads could both pass)

### GR3: Key Security
The secret key never appears in logs, output, or version control.
- **Enforced by:** Key management is handled entirely by `approvals.py`; `links.py` receives the key as a parameter and uses it only for cryptographic operations
- **Already protected:** `data/approval.key` is in `.gitignore`

### GR4: Transaction Integrity
Database errors during decision recording are handled by the caller's transaction management.
- **Enforced by:** `record_decision` does not commit and lets exceptions propagate; `approvals.py` wraps it in `BEGIN IMMEDIATE...COMMIT/ROLLBACK`
- **Never:** Commit or catch exceptions inside `record_decision`

## Out of Scope
- Key rotation or multiple keys
- Link revocation before expiry
- Audit logging of failed validation attempts
- Rate limiting or abuse detection
