# Module 5: Code Generation Plan

This plan implements the four functions in `links.py`. Each step is checked off as it's completed.

## Step 1: Import required modules
- [x] Add imports at the top of `links.py`: `import hmac` and `import hashlib`
- [x] Verify the existing `import sqlite3` and `import re` are present (they may be needed for validation)

## Step 2: Implement sign() function
- [x] Remove the `raise NotImplementedError` line
- [x] Create HMAC object using `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return the hexdigest (which gives 64 lowercase hex characters automatically)
- [x] Verify this is a simple 1-2 line function

## Step 3: Implement make_token() function
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload string by joining the first three parts: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`
- [x] Verify this is a simple 3-4 line function

## Step 4: Implement check_token() function - Structure validation
- [x] Remove the `raise NotImplementedError` line
- [x] Handle empty or whitespace-only tokens: return `("invalid", "", "")` immediately
- [x] Split the token by dots: `parts = token.split(".")`
- [x] Check there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract the four parts: `claim_id, decision, expires_str, provided_signature = parts`

## Step 5: Implement check_token() function - Format validation
- [x] Check claim_id is not empty; if empty, return `("invalid", "", "")`
- [x] Check decision is either "approve" or "reject"; if not, return `("invalid", "", "")`
- [x] Check expires_str contains only digits and is 1-12 characters (reasonable timestamp); if not, return `("invalid", "", "")`
- [x] Check provided_signature is exactly 64 hex characters (use `len()` and check all chars in '0123456789abcdef'); if not, return `("invalid", "", "")`
- [x] Convert expires_str to int: `expires_at = int(expires_str)`

## Step 6: Implement check_token() function - Signature verification
- [x] Reconstruct the payload: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Compute the expected signature: `expected_signature = sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(expected_signature, provided_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 7: Implement check_token() function - Expiry check
- [x] Check if `now >= expires_at`; if true, return `("expired", claim_id, decision)`
- [x] Otherwise, return `("ok", claim_id, decision)`

## Step 8: Implement record_decision() function
- [x] Remove the `raise NotImplementedError` line
- [x] Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Return whether exactly one row was updated: `return cursor.rowcount == 1`
- [x] Verify this is a simple 2-3 line function with no commit call

## Step 9: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and confirm all 10 tests pass
- [x] Run `uv run pytest` and confirm all tests including earlier modules pass
- [x] Run `uv run check.py` and confirm all checks pass
- [x] Run `uv run approvals.py list` to see a waiting claim with links
- [x] Run `uv run approvals.py decide "<approve_link>"` and confirm it prints "Decision recorded: approved"
- [x] Run the same decide command again and confirm it prints "Decision already recorded"

## Critical Implementation Details

**For sign():**
- Encode payload as UTF-8 before hashing
- Use `hashlib.sha256` as the hash algorithm
- Return `hexdigest()` which automatically gives lowercase hex

**For check_token():**
- Use `hmac.compare_digest()` for signature comparison (never `==`)
- Check structure before computing signature (but answer B prioritizes security, so validate signature even if structure checks could be optimized)
- Handle edge cases: empty strings, wrong number of parts, non-digits in expiry
- Expiry check is `>=` (expire at the exact second)

**For record_decision():**
- Use parameterized query with `?` placeholders (prevents SQL injection)
- Include `status = 'manager_review'` in WHERE clause (this is what makes first-click-wins work)
- Return boolean based on `rowcount == 1`
- Do NOT call `conn.commit()` (the caller manages transactions)

## Verification Points

After each step, the following should be true:
- No `NotImplementedError` exceptions remain in `links.py`
- All imports are at the top of the file
- All functions have their docstrings intact (don't remove them)
- No functions call `print()`, `logging`, or access files
- No functions call `conn.commit()`
- The file is properly formatted (check.py will verify this)
