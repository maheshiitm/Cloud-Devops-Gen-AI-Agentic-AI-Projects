import asyncio
from pathlib import Path
import os

for line in Path(".env").read_text().splitlines():
    if "=" in line and not line.lstrip().startswith("#"):
        k, v = line.split("=", 1)
        os.environ[k.strip()] = v.strip().strip('"').strip("'")

from agent import agent
from deepagents import create_deep_agent
from langfuse.langchain import CallbackHandler
from langfuse import get_client

async def main():
    graph = create_deep_agent(**agent.config)
    result = await graph.ainvoke(
        {"messages": [{
            "role": "user",
            "content": "Get the brand guidelines and weekly metrics, create a branded weekly metrics recap graphic, and render it as SVG. Do not publish to Slack."
        }]},
        config={"callbacks": [CallbackHandler()]}
    )
    print("Agent response:", result["messages"][-1].content)
    get_client().flush()
    print("Async workflow trace exported")

asyncio.run(main())
