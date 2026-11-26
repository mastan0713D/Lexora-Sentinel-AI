"""Construct the eight-node LangGraph contract workflow."""
from langgraph.graph import END, START, StateGraph
from app.agents.state import ContractReviewState
from app.agents import nodes
from app.agents.routing import route_after_intake, route_after_validation, route_after_counsel

def build_contract_review_graph():
    graph = StateGraph(ContractReviewState)
    graph.add_node("secure_intake", nodes.secure_intake_node)
    graph.add_node("clause_segmentation", nodes.clause_segmentation_node)
    graph.add_node("legal_retrieval", nodes.legal_retrieval_node)
    graph.add_node("deviation_analysis", nodes.deviation_analysis_node)
    graph.add_node("obligation_extraction", nodes.obligation_extraction_node)
    graph.add_node("validation", nodes.validation_node)
    graph.add_node("counsel_review", nodes.counsel_review_node)
    graph.add_node("reporting", nodes.reporting_node)
    graph.add_edge(START, "secure_intake")
    graph.add_conditional_edges("secure_intake", route_after_intake,
        {"segment": "clause_segmentation", "end": END})
    graph.add_edge("clause_segmentation", "legal_retrieval")
    graph.add_edge("legal_retrieval", "deviation_analysis")
    graph.add_edge("deviation_analysis", "obligation_extraction")
    graph.add_edge("obligation_extraction", "validation")
    graph.add_conditional_edges("validation", route_after_validation,
        {"counsel_review": "counsel_review", "end": END})
    graph.add_conditional_edges("counsel_review", route_after_counsel,
        {"report": "reporting", "end": END})
    graph.add_edge("reporting", END)
    return graph.compile()
