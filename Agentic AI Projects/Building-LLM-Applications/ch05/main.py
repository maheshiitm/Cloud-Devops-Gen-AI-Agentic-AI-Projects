
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from typing import Dict, Any

from models import ResearchState
from agents.assistant_selector import select_assistant
from agents.web_researcher import (
    generate_search_queries,
    perform_web_searches,
    summarize_search_results,
    evaluate_search_relevance
)
from agents.report_writer import write_research_report


def create_research_graph() -> StateGraph:
    """
    Create the LangGraph research graph that coordinates the agents.
    """

    graph = StateGraph(ResearchState)

    # Step 1: Increment the iteration counter
    def increment_iteration(state: Dict[str, Any]) -> Dict[str, Any]:
        new_iteration_count = state.get("iteration_count", 0) + 1

        print(f"\nResearch iteration: {new_iteration_count}")

        return {
            "iteration_count": new_iteration_count
        }

    # Step 2: Decide where the workflow should go next
    def route_based_on_relevance(state: Dict[str, Any]) -> str:

        iteration_count = state.get("iteration_count", 0)

        if iteration_count >= 3:
            print("Reached maximum iterations. Proceeding to write report.")
            return "write_research_report"

        if state.get("should_regenerate_queries", False):
            print(f"Iteration {iteration_count}: Regenerating search queries.")
            return "generate_search_queries"

        print("Search results are relevant. Proceeding to write report.")

        return "write_research_report"

    # Step 3: Register all graph nodes
    graph.add_node("select_assistant", select_assistant)

    graph.add_node(
        "generate_search_queries",
        generate_search_queries
    )

    graph.add_node(
        "perform_web_searches",
        perform_web_searches
    )

    graph.add_node(
        "summarize_search_results",
        summarize_search_results
    )

    graph.add_node(
        "evaluate_search_relevance",
        evaluate_search_relevance
    )

    graph.add_node(
        "increment_iteration",
        increment_iteration
    )

    graph.add_node(
        "write_research_report",
        write_research_report
    )

    # Step 4: Define the normal workflow edges
    graph.add_edge("select_assistant", "generate_search_queries")

    graph.add_edge(
        "generate_search_queries",
        "perform_web_searches"
    )

    graph.add_edge(
        "perform_web_searches",
        "summarize_search_results"
    )

    graph.add_edge(
        "summarize_search_results",
        "evaluate_search_relevance"
    )

    graph.add_edge(
        "evaluate_search_relevance",
        "increment_iteration"
    )

    # Step 5: Define conditional routing
    graph.add_conditional_edges(
        "increment_iteration",
        route_based_on_relevance,
        {
            "generate_search_queries": "generate_search_queries",
            "write_research_report": "write_research_report"
        }
    )

    # Step 6: Finish the workflow
    graph.add_edge("write_research_report", END)

    # Step 7: Set the starting node
    graph.set_entry_point("select_assistant")

    return graph


def run_research(question: str) -> str:
    """
    Run the research graph with a user question.
    """

    research_graph = create_research_graph()

    app = research_graph.compile()

    # Initial graph state
    initial_state = {
        "user_question": question,
        "assistant_info": None,
        "search_queries": None,
        "search_results": None,
        "search_summaries": None,
        "research_summary": None,
        "final_report": None,
        "used_fallback_search": False,
        "relevance_evaluation": None,
        "should_regenerate_queries": None,
        "iteration_count": 0
    }

    result = app.invoke(
        initial_state,
        config={"recursion_limit": 50}
    )

    return result["final_report"]


if __name__ == "__main__":

    question = "What can you tell me about Astorga's roman spas"

    report = run_research(question)

    print("\n\n========== FINAL RESEARCH REPORT ==========\n")

    print(report)
