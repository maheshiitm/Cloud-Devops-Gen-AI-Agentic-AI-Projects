from managed_deepagents import connections, define_mcp

mcp = define_mcp(
    servers={
        "notion": {
            "transport": "http",
            "url": "https://mcp.notion.com/mcp",
            "connection": connections.get("my-notion", {"type": "user"}),
        },
    },
    throw_on_load_error=False,
)
