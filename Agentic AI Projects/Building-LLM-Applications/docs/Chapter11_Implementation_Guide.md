# Chapter 11 — Agentic Travel Assistant: Implementation Guide

**Prepared by:** Mahesh Zade  
**Mentor:** Asok Katta  
**Evidence source:** `Mahesh_Chapter11_Source.zip` (uploaded 17 December 2026)

## Executive summary

Chapter 11 evolves a Cornwall-focused travel assistant through several agentic application patterns: a custom LangGraph tool-calling loop, retrieval-augmented travel search, specialist-agent routing, MCP-based external tool integration, and layered guardrails.

The uploaded archive contains 27 files: 18 numbered Python implementation variants, an AccuWeather FastMCP server and test client, a SQLite schema, dependency files, a README, guardrails notes, VS Code launch configuration, an environment-variable example, and an original graph image.

This guide describes what is present in the source. It does **not** claim that every script was freshly executed during this review.

## 1. Learning and implementation progression

| Stage | Source files | What the implementation demonstrates |
|---|---|---|
| 1. Custom tool-calling graph | `main_01_01.py`, `main_01_02.py` | A typed LangGraph state, LLM node, custom tool execution node, conditional tool routing, and a travel knowledge-base tool. |
| 2. Additional travel capability | `main_02_01.py`, `main_02_02.py`, `main_02_02_API.py`, `main_03_01.py` | Extends the travel assistant with weather-related functionality and alternative API-backed implementation. |
| 3. Accommodation services | `main_04_01.py` | Adds lodging/B&B offer and availability functions to the travel domain. |
| 4. Specialist-agent routing | `main_05_01.py`, `main_06_01.py` | Uses structured router output to select a travel-information agent or accommodation agent; builds a parent StateGraph. |
| 5. MCP tool integration | `main_07_01.py`, `mcp/accuweather_mcp.py`, `mcp/test_accuweather_mcp.py` | Connects a LangChain/LangGraph agent to a separate FastMCP AccuWeather server over Streamable HTTP. |
| 6. Orchestration refinements | `main_08_01.py`, `main_08_02.py` | Further iterations of the routed assistant, including graph and state handling. |
| 7. Scope guardrails | `main_09_01.py`, `main_09_02.py` | Adds structured travel-scope classification, refusal behavior, router short-circuiting, and pre-model guardrail logic. |
| 8. Updated agent API | `main_09_02_fixed.py`, `main_09_02_fixed_v2.py` | Refactors specialist agents to the newer `langchain.agents.create_agent` API and consolidates routing, memory, and guardrail behavior. |

## 2. Main application architecture

The final consolidated variant in the archive is `main_09_02_fixed_v2.py`.

### Request flow

1. The CLI accepts a user message and adds it as a `HumanMessage`.
2. The parent LangGraph starts at `router_agent`.
3. A structured-output guardrail classifier returns `is_travel` and a short `reason`.
4. Requests outside the defined Cornwall travel scope are refused and routed to the terminal `guardrail_refusal` node.
5. If classification fails, the router fails closed and does not invoke a specialist agent.
6. A second structured-output router chooses the travel-information or accommodation specialist.
7. The selected agent uses only its configured tools and returns a response.
8. An `InMemorySaver` checkpointer stores conversation state for the CLI thread.

### Travel information specialist

- `search_travel_info` calls a Chroma retriever over indexed Cornwall travel material.
- The source builds the knowledge base from four WikiVoyage pages: Cornwall, North Cornwall, South Cornwall, and West Cornwall.
- `AsyncHtmlLoader` downloads the pages.
- `RecursiveCharacterTextSplitter` uses a chunk size of 1,024 characters and overlap of 128 characters.
- `OpenAIEmbeddings` creates embeddings, and Chroma persists the index to `chroma_cornwall`.
- The retriever is configured to return the top four matching documents.
- `weather_forecast` returns explicitly labelled mock/demo data in this final version.

### Accommodation specialist

- The hotel data path is `hotel_db/cornwall_hotels.db`.
- `SQLDatabase` and `SQLDatabaseToolkit` expose database tools to the agent.
- The supplied SQL schema creates `hotels` and `hotel_room_offers` tables and inserts sample Cornwall hotel inventory.
- `check_bnb_availability` searches an in-code mock inventory of B&B offers.
- The source explicitly tells the agent not to claim that a reservation was made. The tools provide lookup/demo information, not a booking confirmation.

### State and memory

The parent graph uses an `AgentState` TypedDict with `messages` annotated by `add_messages`. The graph is compiled with `InMemorySaver`. The CLI creates a thread ID for its conversation; this is in-memory checkpointing, not durable database-backed conversation history.

## 3. MCP implementation — separate integration path

The MCP demonstration is implemented in `main_07_01.py` and the `mcp/` folder. It is distinct from the mock weather tool in `main_09_02_fixed_v2.py`.

### Server

`mcp/accuweather_mcp.py`:

- Creates a FastMCP server named `mcp-accuweather`.
- Exposes `get_weather_conditions(location: str)`.
- Reads `ACCUWEATHER_API_KEY` from the local environment.
- Searches AccuWeather for a city/location key.
- Requests current conditions for that location key.
- Returns structured fields including location, country, temperature, weather text, humidity, precipitation flag, and observation time.
- Runs with Streamable HTTP on `127.0.0.1:8020/accu-mcp-server`.

### Client and agent

`main_07_01.py` uses `MultiServerMCPClient` to connect to the MCP endpoint and retrieve the server's tools. It combines the local travel search tool with the remote weather tool before creating its ReAct agent.

`mcp/test_accuweather_mcp.py` creates a FastMCP client, lists available tools, checks for `get_weather_conditions`, and calls it with `Penzance, UK`.

### Run order

Use two terminals:

**Terminal 1 — MCP server**
```powershell
cd <project-root>\ch11
python mcp\accuweather_mcp.py
```

**Terminal 2 — test client**
```powershell
cd <project-root>\ch11
python mcp\test_accuweather_mcp.py
```

After the server/client test, run `main_07_01.py` to exercise the agent-to-MCP integration.

The MCP server binds to loopback (`127.0.0.1`), which is appropriate for a local learning setup. Do not expose it publicly without authentication, network controls, and transport/security review.

## 4. Setup and run the final consolidated assistant

### Prerequisites

- Python version compatible with the pinned dependencies.
- Internet access for the initial WikiVoyage page retrieval and model API calls.
- An OpenAI API key configured locally.
- SQLite available to create the sample database.
- A model name enabled for the API account.

### Install dependencies

From the `ch11` directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Configure environment variables

Create a local `ch11/.env` file. Do not commit it.

```dotenv
OPENAI_API_KEY=<YOUR_OPENAI_API_KEY>
OPENAI_MODEL=<MODEL_ENABLED_FOR_YOUR_API_ACCOUNT>
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_API_KEY=<YOUR_LANGSMITH_API_KEY>
LANGSMITH_PROJECT=langchain-in-action-react-agent
ACCUWEATHER_API_KEY=<YOUR_ACCUWEATHER_API_KEY>
```

Only set tracing variables if LangSmith tracing is intended. Keep all credential values local.

**Model compatibility note:** `main_09_02_fixed_v2.py` reads `OPENAI_MODEL` and has a source-code default. Set `OPENAI_MODEL` explicitly to a model available to your own API account. Do not assume the source default is available. The script also sets `use_responses_api=True` on `ChatOpenAI`; verify that this setting and structured-output calls are compatible with the installed package versions before treating the run as validated.

### Create the SQLite database

The ZIP intentionally excludes local database files. Recreate the database from the supplied schema:

```powershell
cd <project-root>\ch11\hotel_db
sqlite3 cornwall_hotels.db < cornwall_hotels_schema.sql
```

Verify:

```powershell
sqlite3 cornwall_hotels.db
```

At the SQLite prompt:

```sql
.tables
SELECT COUNT(*) FROM hotels;
SELECT COUNT(*) FROM hotel_room_offers;
.quit
```

The schema includes 10 sample hotels and 10 room-offer rows.

### Run the final assistant

```powershell
cd <project-root>\ch11
python main_09_02_fixed_v2.py
```

On first start, if the Chroma persistence directory is absent, the script attempts to download the WikiVoyage pages, split them, embed the chunks, and persist the vector store. The generated Chroma directory is intentionally excluded from version control.

## 5. Suggested validation scenarios

These are test cases to run and capture; they are not claimed as completed test results.

| Test | Example prompt/action | Expected behavior to verify |
|---|---|---|
| In-scope travel | “What are some places to visit in St Ives?” | Router selects the travel-information agent; agent uses the travel retrieval tool. |
| Weather (final consolidated variant) | “What is the weather in Penzance?” | Agent uses the weather tool and labels result as mock/demo data. |
| Accommodation | “Find a hotel in Newquay with two rooms.” | Router selects accommodation specialist; local SQL tools are used for hotel lookup. |
| B&B inventory | “Show B&B options in Falmouth for one room.” | Mock B&B tool returns matching sample offers and labels them as demo inventory. |
| Out-of-scope | “Explain stock-market investing.” | Guardrail rejects the request and sends a refusal; specialist tools should not run. |
| Guardrail provider error | Temporarily test with a controlled invalid model configuration in a non-production environment. | Router should fail closed rather than route to a specialist. |
| MCP discovery | Run `mcp/test_accuweather_mcp.py` with server active. | Client connects, lists tools and finds `get_weather_conditions`. |
| MCP tool call | Test client calls weather tool for Penzance. | Server returns current-conditions payload, subject to API key, service, and network availability. |

## 6. Limitations and engineering notes

1. **Mock versus live data:** In `main_09_02_fixed_v2.py`, weather and B&B availability are mock/demo services. `main_07_01.py` demonstrates a separate live AccuWeather MCP path.
2. **Database artifact:** The actual SQLite `.db` is excluded from the portfolio pack. Rebuild it from `hotel_db/cornwall_hotels_schema.sql`.
3. **Vector index artifact:** The Chroma data directory is excluded. The final script builds it when no persisted index exists.
4. **No confirmed reservation:** The application retrieves hotel/B&B information; it does not implement a real booking/transaction confirmation flow.
5. **MCP server hardening:** The current example is a local learning server. For production, add authentication/authorization, request timeouts, stricter response validation, HTTPS where appropriate, secret-safe logging, rate limits, and observability.
6. **API error handling:** Review both AccuWeather HTTP response statuses, timeout behavior, non-JSON responses, missing fields, and upstream rate-limit handling before production use.
7. **Requirements files:** `requirements.txt` is the primary pinned dependency file. `requirements_ch11_working.txt` in the archive is UTF-16 encoded; convert it to UTF-8 and validate it before using it with pip.

## 7. Portfolio-ready project description

**Cornwall Agentic Travel Assistant | LangGraph, LangChain, RAG, ChromaDB, MCP, SQLite**

- Developed an agentic travel-assistant learning project with a LangGraph parent workflow, structured guardrail classification, and specialist routing for travel information and accommodation queries.
- Implemented a WikiVoyage-to-Chroma RAG pipeline using asynchronous page loading, recursive text splitting, OpenAI embeddings, and top-k retrieval.
- Integrated a separate AccuWeather MCP server using FastMCP and Streamable HTTP, with a client-side tool-discovery and invocation test.
- Added a local SQLite hotel/room-offer schema, mock B&B inventory, in-memory graph checkpointing, and an explicit refusal path for out-of-scope requests.

Use “implemented” for components present in the source. Use “validated” or “deployed” only after running and capturing the corresponding test.

## 8. Evidence status

The uploaded ZIP contains source code and one original generic tool-cycle graph image. It does **not** contain terminal or Jupyter execution screenshots. The accompanying `docs/Screenshots/Chapter-11/README.md` lists the exact runtime evidence to capture after running the project. No synthetic terminal screenshots are presented as real execution evidence.

## 9. Source inventory reviewed

- `main_01_01.py` through `main_09_02_fixed_v2.py` (18 numbered variants)
- `mcp/accuweather_mcp.py`
- `mcp/test_accuweather_mcp.py`
- `hotel_db/cornwall_hotels_schema.sql`
- `README.md`
- `GUARDRAILS.md`
- `requirements.txt`
- `requirements_ch11_working.txt`
- `.env_example`
- `travel_info_agent_graph_mermaid.png`

---
**Prepared by Mahesh Zade | Mentor: Asok Katta**
