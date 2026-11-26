"""Conditional graph routing."""
def route_after_intake(state):
    return "segment" if state.get("workflow_status") == "INTAKE_VALIDATED" else "end"

def route_after_validation(state):
    return "counsel_review" if state.get("validation_status") == "PASSED" else "end"

def route_after_counsel(state):
    # Phase 6 supplies this decision only after authenticated review and graph resume.
    if (state.get("human_decision") == "APPROVED"
            and state.get("reviewer_id")
            and state.get("validation_status") == "PASSED"):
        return "report"
    return "end"
