
import os
from pathlib import Path
from typing import List, Dict, Any, TypedDict, Optional

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# Load environment variables from the Chapter 5 folder
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)


def get_llm() -> ChatOpenAI:
    """Create and return the OpenAI chat model."""

    openai_api_key = os.getenv("OPENAI_API_KEY")

    if not openai_api_key:
        raise ValueError(
            "OPENAI_API_KEY is missing. Please configure ch05/.env"
        )

    return ChatOpenAI(
        api_key=openai_api_key,
        model="gpt-5-nano"
    )


# Define typed dictionaries for state handling
class AssistantInfo(TypedDict):
    assistant_type: str
    assistant_instructions: str
    user_question: str


class SearchQuery(TypedDict):
    search_query: str
    user_question: str


class SearchResult(TypedDict):
    result_url: str
    search_query: str
    user_question: str
    is_fallback: Optional[bool]


class SearchSummary(TypedDict):
    summary: str
    result_url: str
    user_question: str
    is_fallback: Optional[bool]


class ResearchReport(TypedDict):
    report: str


# Graph state
class ResearchState(TypedDict):
    user_question: str
    assistant_info: Optional[AssistantInfo]
    search_queries: Optional[List[SearchQuery]]
    search_results: Optional[List[SearchResult]]
    search_summaries: Optional[List[SearchSummary]]
    research_summary: Optional[str]
    final_report: Optional[str]
    used_fallback_search: Optional[bool]
    relevance_evaluation: Optional[Dict[str, Any]]
    should_regenerate_queries: Optional[bool]
    iteration_count: Optional[int]
