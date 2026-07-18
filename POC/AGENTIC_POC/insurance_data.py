"""In-memory data for the insurance agent POC.

STATIC_INSURANCE_TYPES is reference material -- the kind of content that
belongs in an MCP *resource* (https://gofastmcp.com/servers/resources)
rather than a tool, because it's static, doesn't take arguments beyond a
lookup key, and doesn't have side effects.

FAKE_POLICY_DB / REFUND_REQUESTS / NEW_POLICIES simulate a backend the
agent's *tools* talk to -- dynamic, per-customer, and mutated by actions.
"""

STATIC_INSURANCE_TYPES = {
    "health": {
        "display_name": "Health Insurance",
        "coverage_summary": (
            "Covers hospitalization, outpatient consultations, prescribed "
            "medication, and one annual checkup."
        ),
        "premium_range": "$150 - $450 per month, depending on plan tier and age",
        "eligibility": (
            "Available to individuals aged 18-65; pre-existing conditions "
            "require medical underwriting"
        ),
        "exclusions": (
            "Cosmetic procedures, experimental treatments, and injuries from "
            "extreme sports are not covered"
        ),
    },
    "auto": {
        "display_name": "Auto Insurance",
        "coverage_summary": (
            "Covers collision damage, theft, third-party liability, and "
            "roadside assistance."
        ),
        "premium_range": "$60 - $220 per month, depending on vehicle value and driving history",
        "eligibility": "Requires a valid driver's license and current vehicle registration",
        "exclusions": "Racing, off-road use, and pre-existing vehicle damage are not covered",
    },
}

FAKE_POLICY_DB = {
    "CUST-1001": {
        "policy_id": "POL-H-1001",
        "customer_id": "CUST-1001",
        "insurance_type": "health",
        "plan": "Health Plus",
        "premium": "$310/month",
        "status": "active",
        "start_date": "2025-01-15",
    },
    "CUST-2002": {
        "policy_id": "POL-A-2002",
        "customer_id": "CUST-2002",
        "insurance_type": "auto",
        "plan": "Auto Essential",
        "premium": "$95/month",
        "status": "active",
        "start_date": "2025-06-01",
    },
}

REFUND_REQUESTS: list[dict] = []
NEW_POLICIES: list[dict] = []
