"""Agent-callable business tools for the insurance agent POC.

All simulated -- no real refund is issued, no real policy is created.
"""

import uuid

from langchain_core.tools import tool

from insurance_data import FAKE_POLICY_DB, NEW_POLICIES, REFUND_REQUESTS


@tool
def get_policy(customer_id: str) -> dict:
    """Look up a customer's current insurance policy by customer ID."""
    policy = FAKE_POLICY_DB.get(customer_id)
    if not policy:
        return {"error": f"No policy found for customer_id={customer_id}"}
    return policy


@tool
def request_refund(policy_id: str, reason: str) -> dict:
    """File a refund request against an existing policy. Simulated -- no real refund is issued."""
    request_id = f"REF-{uuid.uuid4().hex[:8].upper()}"
    record = {
        "request_id": request_id,
        "policy_id": policy_id,
        "reason": reason,
        "status": "submitted",
    }
    REFUND_REQUESTS.append(record)
    return record


@tool
def create_policy(customer_id: str, insurance_type: str, plan: str) -> dict:
    """Create a new insurance policy for a customer. Simulated -- no real policy is issued."""
    policy_id = f"POL-{insurance_type[:1].upper()}-{uuid.uuid4().hex[:6].upper()}"
    record = {
        "policy_id": policy_id,
        "customer_id": customer_id,
        "insurance_type": insurance_type,
        "plan": plan,
        "status": "pending_activation",
    }
    NEW_POLICIES.append(record)
    return record


INSURANCE_TOOLS = [get_policy, request_refund, create_policy]
TOOLS_BY_NAME = {t.name: t for t in INSURANCE_TOOLS}
