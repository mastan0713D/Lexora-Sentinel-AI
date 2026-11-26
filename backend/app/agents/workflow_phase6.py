"""
Phase 6 graph builder.

Use this builder instead of the Phase 5 builder after replacing the counsel
node with counsel_review_interrupt. It accepts a persistent checkpointer.
"""
from langgraph.graph import END, START, StateGraph

from app.agents.state import ContractReviewState
from app.agents import nodes
from app.agents.llm_analysis_node import llm_clause_analysis_node
from app.agents.human_review import counsel_review_interrupt


def route_after_intake(state):
    return "segment" if state.get("workflow_status") == "INTAKE_VALIDATED" else "end"
def route_after_llm_analysis(state):
    if state.get("llm_analysis_status") == "COMPLETED":
        return "continue"

    return "end"

def route_after_validation(state):
    return "counsel_review" if state.get("validation_status") == "PASSED" else "end"


def route_after_review(state):
    decision = state.get("human_decision")
    if decision == "APPROVED" and state.get("reviewer_id"):
        return "report"
    return "end"


def build_contract_review_graph(checkpointer):
    graph = StateGraph(ContractReviewState)

    graph.add_node("secure_intake", nodes.secure_intake_node)
    graph.add_node("clause_segmentation", nodes.clause_segmentation_node)
    graph.add_node("gemini_clause_analysis", llm_clause_analysis_node)
    graph.add_node("legal_retrieval", nodes.legal_retrieval_node)
    graph.add_node("deviation_analysis", nodes.deviation_analysis_node)
    graph.add_node("obligation_extraction", nodes.obligation_extraction_node)
    graph.add_node("validation", nodes.validation_node)
    graph.add_node("counsel_review", counsel_review_interrupt)
    graph.add_node("reporting", nodes.reporting_node)

    graph.add_edge(START, "secure_intake")
    graph.add_conditional_edges(
        "secure_intake", route_after_intake,
        {"segment": "clause_segmentation", "end": END},
    )
    graph.add_edge("clause_segmentation", "gemini_clause_analysis")

    graph.add_conditional_edges(
    "gemini_clause_analysis",
    route_after_llm_analysis,
    {
        "continue": "legal_retrieval",
        "end": END,
    },
    )
    graph.add_edge("legal_retrieval", "deviation_analysis")
    graph.add_edge("deviation_analysis", "obligation_extraction")
    graph.add_edge("obligation_extraction", "validation")
    graph.add_conditional_edges(
        "validation", route_after_validation,
        {"counsel_review": "counsel_review", "end": END},
    )
    graph.add_conditional_edges(
        "counsel_review", route_after_review,
        {"report": "reporting", "end": END},
    )
    graph.add_edge("reporting", END)

    return graph.compile(checkpointer=checkpointer)
