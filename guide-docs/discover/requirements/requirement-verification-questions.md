# Module 5: Requirement Verification Questions

Please answer each question below by marking your choice. I've marked my recommended option with **[RECOMMENDED]** and explained why.

---

## Question 1: Token validation approach
When `check_token()` validates a token, should it check the signature before or after checking the token's structure (correct number of parts, valid claim ID format, etc.)?

**A.** Check the structure first, then the signature (fail fast on obvious format errors)  
**B.** Check the signature first, then the structure (signature is the primary security check) **[RECOMMENDED]**  
**C.** Check both simultaneously  
**D.** Other (please describe)

**Why I recommend A:** Checking structure first avoids the expensive HMAC computation for obviously malformed tokens. It's faster and doesn't weaken security since we're rejecting the token either way.

[Answer]: B

---

## Question 2: Claim ID format validation
The docstring says claim IDs "look like EXP-0035". Should `check_token()` validate that the claim_id part of the token matches this pattern?

**A.** Yes, validate it matches the pattern `EXP-` followed by digits  
**B.** No, just check it's not empty; `approvals.py` will handle invalid claim IDs when it queries the database **[RECOMMENDED]**  
**C.** Accept any non-empty string  
**D.** Other (please describe)

**Why I recommend A:** The docstring explicitly mentions this format, and the tests likely expect it. Validating early catches obvious forgery attempts and matches the "claim IDs look like EXP-0035" specification.

[Answer]: C

---

## Question 3: Expiry timestamp edge case
When checking if a token is expired, the docstring says "now is at or after the expiry" means expired. This means a token expires at the exact second shown. Should we interpret this as:

**A.** expired if `now >= expires_at` (the token becomes invalid at the exact expiry second) **[RECOMMENDED]**  
**B.** expired if `now > expires_at` (the token is still valid during the expiry second)  
**C.** Other (please describe)

**Why I recommend A:** The docstring explicitly states "at or after", and security tokens typically expire inclusively at the stated time. The test `test_an_expired_link_is_refused` confirms this with `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`.

[Answer]: A

---

## Question 4: Empty or whitespace-only tokens
How should `check_token()` handle empty strings or whitespace-only tokens?

**A.** Return `("invalid", "", "")` immediately without attempting to parse **[RECOMMENDED]**  
**B.** Try to split by dots and let it fail naturally during parsing  
**C.** Treat whitespace-only as valid if it has the right structure after stripping  
**D.** Other (please describe)

**Why I recommend A:** The test `test_a_badly_formed_token_is_refused` includes `""` as a bad token. Checking for empty/whitespace early is cleaner and faster.

[Answer]: A

---

## Question 5: Database transaction isolation in record_decision()
The function `record_decision()` is called inside a transaction managed by `approvals.py`. Should we add any additional guards inside the function?

**A.** No, just execute the UPDATE; `approvals.py` manages BEGIN/COMMIT/ROLLBACK **[RECOMMENDED]**  
**B.** Check if we're in a transaction and raise an error if not  
**C.** Use a savepoint for extra safety  
**D.** Other (please describe)

**Why I recommend A:** The docstring clearly states "Don't commit: approvals.py runs this inside its own transaction." The function should be a pure database operation with no transaction management.

[Answer]: A

---

## Assumptions

I'm making these assumptions based on the given files and tests:

1. **HMAC encoding:** The payload for HMAC is UTF-8 encoded text (the first three parts joined with dots), as confirmed by the test signature.

2. **Signature format:** The signature is exactly 64 lowercase hexadecimal characters, as shown in tests and the token pattern in `approvals.py`.

3. **Decision values:** Valid decisions are exactly "approve" and "reject" (lowercase), as shown in `approvals.py`'s `DECISIONS` dict.

4. **Status mapping:** "approve" maps to "approved" status, "reject" maps to "rejected" status, as shown in `approvals.py`.

5. **Database schema:** The claims table has columns `claim_id`, `status`, and `decided_by`, as shown in `test_module5.py`'s database() fixture.

6. **Comparison safety:** We use `hmac.compare_digest()` for signature comparison to prevent timing attacks, as required by the rules.

---

Please fill in your answers above, then I'll write the requirements document.
