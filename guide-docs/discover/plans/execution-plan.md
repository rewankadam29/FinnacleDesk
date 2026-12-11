# Module 5: Execution Plan

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions that are currently raising `NotImplementedError`:

1. **`sign(payload, key)`** - Compute HMAC-SHA256 and return as 64 hex characters
2. **`make_token(claim_id, decision, expires_at, key)`** - Build the four-part token with signature
3. **`check_token(token, key, now)`** - Validate structure, signature, and expiry; return outcome tuple
4. **`record_decision(conn, claim_id, new_status)`** - Execute guarded UPDATE; return boolean

This is the only application file that changes.

## Implementation Order

The functions build on each other, so implement in this order:

1. **`sign()`** first - It's the foundation; `make_token()` and `check_token()` both need it.
2. **`make_token()`** second - It uses `sign()` and is simpler than validation.
3. **`check_token()`** third - It's the most complex, validating structure and comparing signatures.
4. **`record_decision()`** last - It's independent of the token functions; it only touches the database.

## Tests to Run

After implementation:
- `uv run pytest tests/test_module5.py` - The 10 locked tests for this module
- `uv run pytest` - All tests including earlier modules (regression check)
- `uv run check.py` - Code style and type checking
- `uv run approvals.py list` - Integration test showing real approval links
- `uv run approvals.py decide "<link>"` - Integration test recording a decision

## What This Plan Will Not Do

- **No changes to given files** - `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` remain unchanged
- **No new application features** - Only filling in the four functions as specified
- **No web server testing during development** - The unit tests run without FastAPI; the web pages are tested manually in the done checks
- **No database schema changes** - The claims and approval_requests tables already exist

## Key Technical Decisions

1. **HMAC computation** - Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()` for the signature
2. **Signature comparison** - Use `hmac.compare_digest()` for constant-time comparison (security requirement)
3. **Token parsing** - Split by dots, validate each part's format, reconstruct payload for signature check
4. **Expiry check** - Use `now >= expires_at` (expire at the exact second, as confirmed in questions)
5. **Database UPDATE** - Use `WHERE claim_id = ? AND status = 'manager_review'` and return `cursor.rowcount == 1`

## Validation Strategy

Each function is validated independently:
- **`sign()`** - Test confirms the signature matches a known expected value
- **`make_token()`** - Test confirms the token has correct structure and passes validation
- **`check_token()`** - Multiple tests confirm valid tokens return "ok", altered tokens return "invalid", and expired tokens return "expired"
- **`record_decision()`** - Tests confirm first click returns True and updates the database, second click returns False and changes nothing
