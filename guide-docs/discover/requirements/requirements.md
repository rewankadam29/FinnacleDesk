# Module 5: Requirements

## Goal

Implement four functions in `links.py` to create and validate signed approval/rejection links for manager decisions, and ensure only the first click counts when a manager decides a claim. Each link carries an HMAC-SHA256 signature that prevents forgery, and decisions are recorded with a guarded database UPDATE that makes "first click wins" automatic even when two clicks arrive simultaneously.

## Functional Requirements

### FR-1: Create HMAC-SHA256 signatures (sign function)
The `sign(payload, key)` function computes an HMAC-SHA256 signature of the payload string using the given key, and returns it as 64 lowercase hexadecimal characters. The payload is encoded as UTF-8 before signing. This signature proves that only someone with the secret key could have created the token.

**Test:** `test_the_signature_is_hmac_sha256_in_hex` checks that the signature matches the expected value for a known payload and key, that different payloads and keys produce different signatures, and that the output contains only hex characters (0-9, a-f).

### FR-2: Build signed tokens (make_token function)
The `make_token(claim_id, decision, expires_at, key)` function builds a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (from `sign()`) of the first three parts joined by dots. For example: `EXP-0035.approve.1795755245.c4cc7040...`. This structure makes the token self-contained: everything needed to verify it is in the token itself.

**Test:** `test_a_good_link_works` verifies that a token starts with the correct prefix, has exactly three dots (four parts), and passes validation with `check_token()`.

### FR-3: Validate tokens (check_token function)
The `check_token(token, key, now)` function validates a token and returns a tuple `(outcome, claim_id, decision)`. The outcome is one of three strings:

- **"invalid"**: The token has the wrong structure (not four parts separated by dots, decision is not "approve" or "reject", expiry is not digits, signature is not 64 hex characters, claim_id is empty), or the signature doesn't match when recomputed. When invalid, return `("invalid", "", "")`.
- **"expired"**: The token's signature is correct but `now >= expires_at` (the current time is at or after the expiry timestamp). Return `("expired", claim_id, decision)` so the system knows which claim and decision were attempted.
- **"ok"**: The token is well-formed, the signature matches, and the expiry hasn't passed. Return `("ok", claim_id, decision)`.

Signatures must be compared with `hmac.compare_digest()`, never with `==`, to prevent timing attacks where an attacker measures how long the comparison takes to guess characters of the signature.

**Test:** `test_a_changed_letter_is_refused` changes one character in various parts of a valid token (signature, decision, claim ID, expiry) and confirms each is rejected as invalid. `test_a_link_signed_with_another_key_is_refused` verifies that a token signed with a different key fails. `test_a_badly_formed_token_is_refused` checks empty strings and malformed tokens. `test_an_expired_link_is_refused` confirms that tokens at or past their expiry are marked expired, not ok.

### FR-4: Record the first decision only (record_decision function)
The `record_decision(conn, claim_id, new_status)` function records the manager's decision (new_status is "approved" or "rejected") only if the claim's current status is still "manager_review". It uses one SQL UPDATE statement:

```sql
UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'
```

The WHERE clause includes both the claim_id match and the status check, so the UPDATE only changes a row if the claim is still waiting. The function returns the row count as a boolean: `True` if exactly one row was updated (this click was first), `False` if zero rows were updated (someone already decided). The function does not commit; `approvals.py` manages the transaction.

**Test:** `test_the_first_click_records_the_decision` creates a database with one claim in manager_review status, calls `record_decision()` with "approved", and verifies it returns True and the database now shows status="approved" and decided_by="manager". `test_a_second_click_changes_nothing` calls `record_decision()` twice with different decisions and confirms the second returns False and the status remains from the first. `test_a_claim_that_is_not_waiting_is_never_changed` sets a claim to "refused" status and confirms `record_decision()` returns False and leaves it refused.

## Guardrails

**G-1: Signatures prevent forgery and tampering**
Every token includes an HMAC-SHA256 signature covering the claim_id, decision, and expiry. HMAC is a cryptographic message authentication code: without the secret key (stored in `data/approval.key` and never leaving the server), no one can create a valid signature. Changing even one character in the claim ID, decision, or expiry invalidates the signature. This means a manager can't alter a Reject link to say Approve, and an attacker can't forge a link for a different claim.

**How enforced:** The `make_token()` function computes the signature over exactly the first three parts (`claim_id.decision.expires_at`), and `check_token()` recomputes it the same way and compares with `hmac.compare_digest()`. If the token text doesn't match what was signed, the signature comparison fails and the function returns "invalid". The key never appears in logs, URLs, or git commits; it's generated once and stored in `data/approval.key`, which is in `.gitignore`.

**G-2: Timing-safe signature comparison**
Signatures are compared with `hmac.compare_digest()`, never with the `==` operator. This is a security requirement: `==` stops at the first mismatched character, so an attacker can measure how long the comparison takes and guess the signature byte by byte. `hmac.compare_digest()` takes constant time regardless of where the difference is, preventing this attack.

**How enforced:** The code uses `hmac.compare_digest(computed_signature, provided_signature)` in `check_token()`. The module checklist includes this as a "Must" item, and code review will catch any use of `==` for signatures.

**G-3: First click wins, even with concurrent requests**
When two clicks arrive at the same moment (for example, the manager double-clicks, or clicks Approve in one tab and Reject in another), only the first decision is recorded; the second changes nothing. This happens automatically through the database, with no locks or race conditions.

**How enforced:** The `record_decision()` function uses a single UPDATE with a WHERE clause that includes `status = 'manager_review'`. On the first click, the status is manager_review, so the UPDATE changes it to "approved" or "rejected" and returns row count 1. On the second click (even one millisecond later), the status is no longer manager_review, so the WHERE clause matches zero rows and nothing changes. SQLite's ACID properties guarantee this works correctly even if two requests run simultaneously: one will see manager_review and win; the other will see the new status (the transaction serializes them). There is no "read status, check it, then write" pattern that could allow both to pass the check.

**G-4: Decisions are transactional**
Each decision is recorded inside a transaction managed by `approvals.py`. If anything fails after the UPDATE (for example, logging the decision in the approval_requests table), the transaction rolls back and the claim remains in manager_review status. The manager can try again.

**How enforced:** `record_decision()` does not call `conn.commit()`. It performs only the UPDATE and returns the row count. The caller (`approvals.py`'s `decide()` function) wraps it in `BEGIN IMMEDIATE ... COMMIT`, and catches exceptions to roll back on failure. This keeps the function simple and testable: tests can call it in their own transaction or no transaction.

## Testing Strategy

- **Unit tests (locked):** `tests/test_module5.py` has 10 tests covering signature computation, token construction, validation of good and bad tokens (wrong signature, changed character, wrong key, bad structure, expired), and the first-click-wins behavior with an in-memory database. All tests are self-contained with no dependencies on files or the web server.

- **Integration tests (success criteria):** `uv run approvals.py list` shows real approval links for a waiting claim, and `uv run approvals.py decide "<link>"` records the decision and prints "Decision recorded: approved". Running the same command again prints "Decision already recorded", confirming the second click changed nothing.

- **Linter:** `uv run check.py` confirms the code meets style and type standards.

- **Regression:** `uv run pytest` runs all tests, including earlier modules', to ensure this change doesn't break existing features.
