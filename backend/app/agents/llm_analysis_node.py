
from typing import Any

from app.llm.gemini_client import GeminiClient


def llm_clause_analysis_node(
    state: dict[str, Any],
) -> dict[str, Any]:
    """
    Analyze contract clauses using Gemini.

    Important safeguards:
    - Original contract clauses are never modified.
    - Gemini output is stored separately.
    - Every result remains subject to human review.
    - An LLM failure does not silently approve or discard a clause.
    """

    clauses = state.get("clauses", [])

    if not clauses:
        return {
            "llm_analysis": [],
            "llm_analysis_status": "SKIPPED_NO_CLAUSES",
        }

    try:
        client = GeminiClient()
    except Exception as exc:
        return {
            "llm_analysis": [],
            "llm_analysis_status": "UNAVAILABLE",
            "llm_analysis_error": str(exc),
        }

    analyses = []
    errors = []

    for clause in clauses:
        clause_id = clause.get("clause_id")

        try:
            result = client.analyze_clause(clause.get("text", ""))

            analysis = result.model_dump()

            # Never allow Gemini to certify its own result.
            analysis["uncertainty"] = True

            analyses.append({
                "clause_id": clause_id,
                "analysis": analysis,
                "review_required": True,
            })

        except Exception as exc:
            errors.append({
                "clause_id": clause_id,
                "error": str(exc),
            })

    return {
        "llm_analysis": analyses,
        "llm_analysis_status": (
            "COMPLETED" if not errors
            else "PARTIAL_FAILURE" if analyses
            else "FAILED"
        ),
        "llm_analysis_errors": errors,
    }
