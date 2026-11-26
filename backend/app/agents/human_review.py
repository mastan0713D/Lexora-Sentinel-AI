"""
Durable human-review pause/resume helpers for LangGraph.

The authenticated API/service layer must supply reviewer identity.
Never accept reviewer identity directly from an untrusted browser payload.
"""
from typing import Any

from langgraph.types import interrupt


def counsel_review_interrupt(state: dict[str, Any]) -> dict[str, Any]:
    """Pause the graph until an authenticated reviewer submits a decision."""
    if state.get("validation_status") != "PASSED":
        return {
            "workflow_status": "BLOCKED_VALIDATION",
            "human_decision": "NOT_READY",
        }

    # On the first execution this pauses and persists the graph.
    # On resume, interrupt() returns the value supplied by the trusted service.
    decision = interrupt({
        "type": "counsel_review",
        "matter_id": state.get("matter_id"),
        "contract_id": state.get("contract_id"),
        "summary": "Contract analysis is ready for authorized counsel review.",
        "allowed_decisions": ["APPROVED", "REJECTED", "CHANGES_REQUESTED"],
    })

    if not isinstance(decision, dict):
        raise ValueError("Invalid reviewer decision payload.")

    action = str(decision.get("decision", "")).upper()
    reviewer_id = str(decision.get("reviewer_id", "")).strip()
    comments = str(decision.get("comments", "")).strip()
    timestamp = str(decision.get("review_timestamp", "")).strip()

    if action not in {"APPROVED", "REJECTED", "CHANGES_REQUESTED"}:
        raise ValueError("Unsupported reviewer decision.")
    if not reviewer_id or not timestamp:
        raise ValueError("Authenticated reviewer identity and timestamp are required.")
    if action in {"REJECTED", "CHANGES_REQUESTED"} and not comments:
        raise ValueError("Comments are required for rejection or requested changes.")

    return {
        "human_decision": action,
        "reviewer_id": reviewer_id,
        "reviewer_comments": comments,
        "review_timestamp": timestamp,
        "workflow_status": (
            "COUNSEL_APPROVED" if action == "APPROVED"
            else "COUNSEL_REJECTED" if action == "REJECTED"
            else "CHANGES_REQUESTED"
        ),
    }
