
"""Typed shared state for the eight-node contract workflow."""

from typing import Any, TypedDict


class ContractReviewState(TypedDict, total=False):
    matter_id: str
    contract_id: str
    contract_text: str

    pages: list[dict[str, Any]]
    contract_metadata: dict[str, Any]

    clauses: list[dict[str, Any]]
    llm_analysis: list[dict[str, Any]]
    llm_analysis_status: str
    llm_analysis_error: str
    llm_analysis_errors: list[dict[str, Any]]
    retrieved_evidence: list[dict[str, Any]]

    # Evidence quality and relevance tracking
    evidence_quality: list[dict[str, Any]]
    evidence_warnings: list[str]

    deviation_results: list[dict[str, Any]]

    # Phase 8: Risk intelligence summary
    risk_summary: dict[str, Any]

    obligations: list[dict[str, Any]]
    obligation_summary: dict[str, Any]
    validation_status: str
    validation_errors: list[str]

    human_decision: str
    reviewer_id: str
    reviewer_comments: str
    review_timestamp: str

    workflow_status: str
    error_message: str
    final_report: dict[str, Any]
