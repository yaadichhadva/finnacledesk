# Requirement Verification Questions - Module 5

## Question 1: Token format validation strictness
When checking a token's form, how strictly should the claim ID pattern be validated?

A. Accept any claim ID that starts with "EXP-" followed by one or more digits (EXP-0, EXP-035, EXP-0035 all pass)  
B. Require exactly the pattern EXP-\d{4} (four digits, so EXP-0035 passes but EXP-035 and EXP-0 fail)  
C. **Accept EXP- followed by one or more digits, matching the test pattern** ✓  
D. Other (please describe)

**Recommended: C**  
The test `test_a_good_link_works` uses "EXP-0035" and the token pattern in `approvals.py` shows `EXP-\d+` (one or more digits), so we should match that existing pattern without being stricter than needed.

[Answer]: Accept EXP- followed by one or more digits, matching the test pattern

---

## Question 2: Expired token handling
When a token is exactly at its expiry time (now == expires_at), should it be considered expired?

A. No, allow it (expired only when now > expires_at)  
B. **Yes, refuse it (expired when now >= expires_at)** ✓  
C. Add a grace period of a few seconds  
D. Other (please describe)

**Recommended: B**  
The test `test_an_expired_link_is_refused` explicitly checks that `now = expires_at` returns "expired", so tokens are invalid at the exact expiry moment.

[Answer]:  at or after the expiry it is expired.

---

## Question 3: Database error handling in record_decision
If the UPDATE statement fails for reasons other than the status check (e.g., database locked, constraint violation), what should happen?

A. Return False (treat it like a second click)  
B. **Let the exception propagate to the caller** ✓  
C. Log the error and return False  
D. Other (please describe)

**Recommended: B**  
The function's docstring says it doesn't commit and that `approvals.py` manages the transaction, which includes a try/except that rolls back on any exception. Database errors should propagate so the transaction can be properly rolled back.

[Answer]: Let the exception propagate to the caller

---

## Question 4: Signature computation message encoding
The docstring says the signature is computed over "payload (as UTF-8)". Should we explicitly encode the payload string?

A. No, `hmac` accepts strings directly  
B. **Yes, explicitly call `.encode('utf-8')` on the payload** ✓  
C. Use the default encoding without specifying  
D. Other (please describe)

**Recommended: B**  
Python's `hmac` module requires bytes for the message parameter. The docstring explicitly says "as UTF-8", so we should encode the payload string with `.encode('utf-8')`.

[Answer]: Yes, explicitly call `.encode('utf-8')` on the payload

---

## Assumptions

1. **Token structure**: The token is exactly `claim_id.decision.expires_at.signature` with no spaces or additional fields, matching the format described in the docstrings and test cases.

2. **Decision values**: Only "approve" and "reject" are valid decision values, as shown in `approvals.py` DECISIONS dict.

3. **Signature format**: The signature is 64 lowercase hexadecimal characters, as verified by the test checking all characters are in "0123456789abcdef".

4. **Row count interpretation**: An UPDATE that affects 0 rows means the claim was not in 'manager_review' status, so this was not the first click.

5. **Transaction management**: Since `record_decision()` doesn't commit and `approvals.py` wraps it in `BEGIN IMMEDIATE...COMMIT/ROLLBACK`, we don't need any transaction handling in `record_decision()`.
