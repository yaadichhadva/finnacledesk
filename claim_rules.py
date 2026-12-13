"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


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
    # Step 1: Parse the expense date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Build the duplicate detection set
    seen_claims = set()
    for earlier in earlier_claims:
        normalized_vendor = " ".join(earlier["vendor"].split()).upper()
        earlier_date = date.fromisoformat(earlier["expense_date"])
        seen_claims.add((normalized_vendor, earlier_date))
    
    checks = []
    
    # Step 3: Implement FIN-001 meal limit check
    meal_limits = rules["meal_limit"]
    grade = claim["grade"]
    if grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = claim["amount"] <= limit
        checked = f"{claim['amount']} <= {limit} for grade {grade}"
    else:
        limit = None
        fin001_passed = False
        checked = f"no limit for grade '{grade}'"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal expense limit",
        "checked": checked,
        "passed": fin001_passed
    })
    
    # Step 4: Implement FIN-003 deadline check
    days_old = (today - expense_date).days
    max_age_days = rules["max_age_days"]
    fin003_passed = days_old <= max_age_days
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense date within deadline",
        "checked": f"{days_old} days old <= {max_age_days} days",
        "passed": fin003_passed
    })
    
    # Step 5: Implement FIN-008 duplicate check
    normalized_vendor = " ".join(claim["vendor"].split()).upper()
    is_duplicate = (normalized_vendor, expense_date) in seen_claims
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate claim",
        "checked": f"vendor '{normalized_vendor}' on {expense_date}" + (" is a duplicate" if is_duplicate else " is unique"),
        "passed": not is_duplicate
    })
    
    # Step 6: Determine the decision and decided_by
    if is_duplicate:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and not is_duplicate:
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        decision = "manager_review"
        decided_by = ""
    
    # Step 7: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
