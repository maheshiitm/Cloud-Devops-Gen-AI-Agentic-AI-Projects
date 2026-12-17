# -----------------------------------------------------------------------------
# Install (once):
#   pip install langchain langchain-community langchain-openai langchain-chroma \
#               langchain-text-splitters langgraph python-dotenv \
#               beautifulsoup4 html2text chromadb pyowm
#
# Required entries in your .env file:
#   OPENAI_API_KEY=...
#   OPENWEATHERMAP_API_KEY=...        (free key from https://openweathermap.org/api)
#   USER_AGENT=UKTravelAssistant/1.0 (your_email@example.com)
#   OPENAI_MODEL=...                  (optional; defaults to gpt-6-luna)
# -----------------------------------------------------------------------------

# -----------------------------------------------------------------------------
# Import libraries
# -----------------------------------------------------------------------------

import os
import asyncio
import operator
from typing import Annotated, Optional, Sequence, TypedDict

from dotenv import load_dotenv

# Load environment variables first, so that libraries imported below
# (and the OpenWeatherMap wrapper) can see them.
load_dotenv()

from langchain_community.document_loaders import AsyncHtmlLoader
from langchain_community.document_transformers import Html2TextTransformer
from langchain_community.utilities import OpenWeatherMapAPIWrapper
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, ToolMessage, SystemMessage
from langchain_core.tools import tool

from langgraph.graph import StateGraph
from langgraph.prebuilt import tools_condition

# -----------------------------------------------------------------------------
# 1. Prepare knowledge base at startup
# -----------------------------------------------------------------------------

UK_DESTINATIONS = [  # Add more WikiVoyage page names here
    "Cornwall",
    "North_Cornwall",
    "South_Cornwall",
    "West_Cornwall",
]


async def build_vectorstore(destinations: Sequence[str]) -> Chroma:
    """Download WikiVoyage pages and create a Chroma vector store."""
    urls = [f"https://en.wikivoyage.org/wiki/{slug}" for slug in destinations]
    loader = AsyncHtmlLoader(urls)
    print("Downloading destination pages ...")
    docs = await loader.aload()

    # Convert raw HTML to clean text so the embeddings are not full of markup
    docs = Html2TextTransformer().transform_documents(docs)

    splitter = RecursiveCharacterTextSplitter(chunk_size=1024, chunk_overlap=128)
    chunks = splitter.split_documents(docs)

    print(f"Embedding {len(chunks)} chunks ...")
    vectordb_client = Chroma.from_documents(chunks, embedding=OpenAIEmbeddings())
    print("Vector store ready.\n")
    return vectordb_client


# Singleton pattern (build once)
_ti_vectorstore_client: Optional[Chroma] = None


def get_travel_info_vectorstore() -> Chroma:
    """Build the vector store on first use and return the cached client."""
    global _ti_vectorstore_client
    if _ti_vectorstore_client is None:
        if not os.environ.get("OPENAI_API_KEY"):
            raise RuntimeError("Set the OPENAI_API_KEY env variable and re-run.")
        _ti_vectorstore_client = asyncio.run(build_vectorstore(UK_DESTINATIONS))
    return _ti_vectorstore_client


ti_vectorstore_client = get_travel_info_vectorstore()
ti_retriever = ti_vectorstore_client.as_retriever(search_kwargs={"k": 4})

# -----------------------------------------------------------------------------
# 2. Weather service (real, via OpenWeatherMap)
# -----------------------------------------------------------------------------

if not os.environ.get("OPENWEATHERMAP_API_KEY"):
    raise RuntimeError("Set the OPENWEATHERMAP_API_KEY env variable and re-run.")

# The wrapper reads OPENWEATHERMAP_API_KEY from the environment
weather_client = OpenWeatherMapAPIWrapper()

# -----------------------------------------------------------------------------
# 3. Define the tools
# -----------------------------------------------------------------------------


@tool(description="""Search travel information 
about destinations in England.""")
def search_travel_info(query: str) -> str:
    """Search embedded WikiVoyage content for information about
    destinations in England."""
    docs = ti_retriever.invoke(query)
    return "\n---\n".join(d.page_content for d in docs[:4])


@tool(description="Get the weather forecast, given a town name.")
def weather_forecast(town: str) -> str:
    """Get the CURRENT real-time weather for a town in the UK
    (for example 'Truro' or 'Penzance'). Returns temperature, humidity,
    wind, cloud cover and a short description."""
    location = town.strip()
    # OpenWeatherMap expects "City,CountryCode"; default to the UK
    if "," not in location:
        location = f"{location},GB"
    try:
        return weather_client.run(location)
    except Exception as exc:  # network error, unknown town, bad API key, ...
        return f"Error: could not get weather for '{town}': {exc}"


# ----------------------------------------------------------------------------
# 4. Configure LLM with tool awareness
# ----------------------------------------------------------------------------

TOOLS = [search_travel_info, weather_forecast]

# Change the model name here (or set OPENAI_MODEL in .env) if your account
# does not have access to it.
llm_model = ChatOpenAI(
    model=os.environ.get("OPENAI_MODEL", "gpt-6-luna"),
    use_responses_api=True,
)
llm_with_tools = llm_model.bind_tools(TOOLS)

# ----------------------------------------------------------------------------
# 5. Initialize the dependencies for the LangGraph graph
# ----------------------------------------------------------------------------


class AgentState(TypedDict):
    """The agent state only contains LLM messages, appended turn by turn."""
    messages: Annotated[Sequence[BaseMessage], operator.add]


class ToolsExecutionNode:
    """Execute tools requested by the LLM in the last AIMessage."""

    def __init__(self, tools: Sequence):
        self._tools_by_name = {t.name: t for t in tools}

    def __call__(self, state: dict) -> dict:
        messages: Sequence[BaseMessage] = state.get("messages", [])
        last_msg = messages[-1]
        tool_messages: list[ToolMessage] = []

        for tool_call in getattr(last_msg, "tool_calls", []):
            tool_name = tool_call["name"]
            tool_obj = self._tools_by_name.get(tool_name)
            
            if tool_obj is None:
                result = f"Error: unknown tool '{tool_name}'."
            else:
                result = tool_obj.invoke(tool_call["args"])
                print(f"[tool] {tool_name}({tool_call['args']}) -> {str(result)[:200]}")
            tool_messages.append(
                ToolMessage(
                    content=str(result),
                    name=tool_name,
                    tool_call_id=tool_call["id"],
                )
            )
        return {"messages": tool_messages}


tools_execution_node = ToolsExecutionNode(TOOLS)


def llm_node(state: AgentState) -> dict:
    """LLM node that decides whether to call a tool or answer."""
    current_messages = state["messages"] 
    system_message = SystemMessage(content="""You are a helpful assistant 
    that can search travel information and get the weather forecast. 
    Only use the tools to find the information 
    you need (including town names).""") 
    current_messages.append(system_message) 
    response_message = llm_with_tools.invoke(state["messages"])
    return {"messages": [response_message]}


# ----------------------------------------------------------------------------
# 6. Build the LangGraph graph (llm_node + tools node)
# ----------------------------------------------------------------------------

builder = StateGraph(AgentState)
builder.add_node("llm_node", llm_node)
builder.add_node("tools", tools_execution_node)

# Route to "tools" if the LLM requested tool calls, otherwise end the graph
builder.add_conditional_edges("llm_node", tools_condition)
builder.add_edge("tools", "llm_node")

builder.set_entry_point("llm_node")
travel_info_agent = builder.compile()

# ----------------------------------------------------------------------------
# 7. Simple CLI interface
# ----------------------------------------------------------------------------


def message_text(msg: BaseMessage) -> str:
    """Return plain text from a message (the Responses API may return
    content as a list of blocks instead of a string)."""
    content = msg.content
    if isinstance(content, str):
        return content
    parts = []
    for block in content:
        if isinstance(block, str):
            parts.append(block)
        elif isinstance(block, dict) and block.get("type") == "text":
            parts.append(block.get("text", ""))
    return "".join(parts)


def chat_loop() -> None:
    print("UK Travel Assistant (type 'exit' to quit)")
    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit"}:
            break
        state = {"messages": [HumanMessage(content=user_input)]}
        result = travel_info_agent.invoke(state)
        print(f"Assistant: {message_text(result['messages'][-1])}\n")


if __name__ == "__main__":
    chat_loop()
