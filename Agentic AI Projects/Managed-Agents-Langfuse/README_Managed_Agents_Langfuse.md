# Managed Design Agent with Langfuse Tracing

A LangChain Academy Managed Agents / DeepAgents design workflow that retrieves brand guidance and weekly metrics, creates a branded metrics recap graphic, renders it as PNG, and exports a trace through Langfuse. Slack publishing is guarded by human approval and was intentionally not invoked in the successful demo run.

## Project outcome

- Agent definition named `design-studio`
- Brand and weekly-metrics tools wired into the agent
- SVG rendering tool that saves the original SVG and a PNG preview locally
- Brand-lint middleware and a `critic` subagent for review
- Human-in-the-loop decision gate on `publish_design`
- Async local workflow harness with Langfuse callback tracing
- Generated deliverables: `sandbox/weekly-metrics-recap.svg` and `sandbox/weekly-metrics-recap.png`

## Architecture

```mermaid
flowchart TD
    U[User request] --> W[trace_workflow.py]
    W --> G[Create graph from agent.config]
    G --> A[Managed Design Agent]
    A --> B[get_brand tool]
    A --> M[get_weekly_metrics tool]
    A --> R[render_svg tool]
    A --> L[brand_lint middleware]
    A --> C[critic subagent]
    A --> P[publish_design tool]
    P --> H{Human approval}
    H -->|approve / edit / reject| S[Slack publishing decision]
    R --> F[Local sandbox SVG + PNG]
    G --> LF[Langfuse CallbackHandler]
    LF --> T[Langfuse Cloud trace]
```

### Main components

| Component | Purpose |
|---|---|
| `agent.py` | Defines the agent, model, tools, middleware, approval interrupt, and critic subagent |
| `tools/brand.py` | Retrieves brand information |
| `tools/data.py` | Retrieves weekly metrics |
| `tools/render_svg.py` | Writes source SVG and rasterized PNG preview to `sandbox/` |
| `tools/slack_tools.py` | Slack publishing tool behind approval gate |
| `middleware/brand_lint.py` | Checks brand compliance in the agent workflow |
| `skills/brand-guidelines/SKILL.md` | Brand rules available to the agent and critic |
| `skills/quote-card/` and other `skills/` | Reusable design/task instructions |
| `trace_workflow.py` | Loads local environment values, creates the graph from the definition, invokes it asynchronously, and attaches Langfuse tracing |

## Example result

The successful run created a branded weekly metrics recap for the week of **November 2, 2026**, with these reported figures:

- Orders: **3,128** (+6.6%)
- New customers: **1,284** (+7.3%)
- Average rating: **4.8/5** (+2.1%)

The agent reported that the SVG and PNG were saved as `weekly-metrics-recap`. Slack publishing was not performed.

## Requirements

- Windows PowerShell or another terminal
- Python environment managed with `uv`
- API credentials for the model provider used by the project
- Langfuse Cloud project and API keys
- Access to the project dependencies listed in `pyproject.toml`

## Setup (PowerShell)

From the project root:

```powershell
uv sync
```

Create a local `.env` file in the project root. Use your own keys; never commit this file.

```dotenv
LANGFUSE_SECRET_KEY=your_langfuse_secret_key
LANGFUSE_PUBLIC_KEY=your_langfuse_public_key
LANGFUSE_BASE_URL=https://cloud.langfuse.com
```

Add the model-provider credentials required by your local environment and project. Do not paste secrets into README, screenshots, or source control.

The workflow script reads `.env` into the process environment before importing the agent and Langfuse callback.

## Run the workflow

```powershell
uv run python trace_workflow.py
```

The workflow uses `graph.ainvoke(...)` because the project middleware includes async-only behavior. A synchronous `graph.invoke(...)` attempt produced a `NotImplementedError` for synchronous `wrap_tool_call`; switching to `ainvoke` resolved this.

Expected local output files:

```text
sandbox/
  weekly-metrics-recap.svg
  weekly-metrics-recap.png
```

Check them:

```powershell
Get-ChildItem .\sandbox\weekly-metrics-recap.*
```

## Langfuse tracing

The tracing harness imports:

```python
from langfuse.langchain import CallbackHandler
from langfuse import get_client
```

It creates a graph from the managed agent definition and attaches a callback to the invocation:

```python
config={"callbacks": [CallbackHandler()]}
```

After invocation, it calls:

```python
get_client().flush()
```

The successful local run printed `Async workflow trace exported`; the Langfuse authentication check returned `True`, and the Langfuse callback handler was available. The test graph run was visible in Langfuse Cloud.

### LangSmith and Langfuse: what was established

- Langfuse callback-based tracing was verified in the local LangGraph invocation and produced visible Cloud traces.
- The Managed Agent definition itself is a configuration object; the local harness materializes a graph from `agent.config` and attaches the callback at invocation time.
- The managed runtime did not expose an obvious direct callback injection point in the explored setup, so `trace_workflow.py` serves as a practical local observability harness for the agent composition.
- A definitive LangSmith root cause was **not proven** in the evidence available for this project. LangSmith and Langfuse are separate tracing services; their keys, endpoints, callback configuration, and runtime integration must be configured independently. Do not claim that LangSmith itself is broken or that a particular key was wrong unless a matching error log confirms it.
- This project documents the successful Langfuse path and the integration boundary honestly rather than presenting an unverified LangSmith diagnosis.

## Human approval / Slack safety

The agent has an interrupt on `publish_design` with decisions `approve`, `edit`, and `reject`. The successful metrics-graphic run explicitly requested **not to publish to Slack**. This avoids representing a local demo as a live Slack publication.

## GitHub submission

The project was committed and pushed inside the portfolio repository:

`Agentic AI Projects/Managed-Agents-Langfuse/`

Portfolio URL:
https://github.com/maheshiitm/Cloud-Devops-Gen-AI-Agentic-AI-Projects/tree/main/Agentic%20AI%20Projects/Managed-Agents-Langfuse

The project commit in the portfolio repository was `4dc6d8d` (`Add managed design agent with Langfuse tracing`).

## Evidence checklist

Capture or attach these evidence items for a report/demo:

1. GitHub project directory showing the README and code files
2. Langfuse Cloud trace view for the successful test
3. PowerShell output from `uv run python trace_workflow.py`
4. PowerShell output showing both generated SVG and PNG files
5. The generated PNG graphic preview
6. Agent configuration showing tools, middleware, critic subagent, and approval interrupt

## Security and limitations

- Keep `.env` and `.env.*` files out of Git.
- Never include secret keys, tokens, or encrypted model reasoning payloads in screenshots or documentation.
- The successful workflow generated the graphic and trace; it did not publish to Slack.
- Langfuse tracing is verified for the local graph harness, not claimed as a turnkey callback injection into every Managed Agent hosted runtime.
