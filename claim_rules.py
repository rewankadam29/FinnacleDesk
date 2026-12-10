"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: lowercase, collapse multiple spaces to one, strip ends."""
    return re.sub(r"\s+", " ", vendor.strip()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Build set of (normalized_vendor, date) pairs from earlier claims for O(1) duplicate lookup
    earlier_set = {
        (_normalize_vendor(ec["vendor"]), ec["expense_date"])
        for ec in earlier_claims
    }
    
    # Parse expense date from string to date object for calendar-correct comparison
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # FIN-001: Check meal limit for the employee's grade
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    
    if grade and grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = claim["amount"] <= limit
        fin001_checked = f"₹{claim['amount']:,.2f} against limit of ₹{limit:,.2f} for grade {grade}"
    else:
        # No limit known for this grade - cannot approve
        fin001_passed = False
        fin001_checked = f"grade '{grade}' not found in meal limits" if grade else "grade is unknown"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # FIN-003: Check 30-day deadline
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Expense within deadline",
        "checked": f"{age_days} days old (limit: {max_age} days)",
        "passed": fin003_passed
    }
    
    # FIN-008: Check for duplicate (same normalized vendor and date)
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        fin008_checked = f"duplicate found: vendor '{claim['vendor']}' on {claim['expense_date']}"
    else:
        fin008_checked = f"no duplicate: vendor '{claim['vendor']}' on {claim['expense_date']}"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Collect all checks in order
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Determine decision and decided_by based on which checks passed
    # Priority: FIN-008 (duplicate) > FIN-003 (deadline) > all pass > FIN-001 (limit)
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and fin008_passed:
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # FIN-001 failed (over limit or unknown grade) - escalate to manager
        decision = "manager_review"
        decided_by = ""
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
