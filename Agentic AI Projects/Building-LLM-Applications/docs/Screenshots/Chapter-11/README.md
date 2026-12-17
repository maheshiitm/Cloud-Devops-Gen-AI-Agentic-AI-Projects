# Chapter 11 Runtime Evidence — Capture Checklist

The uploaded source ZIP contained Python source, setup files, schema, guardrails notes, and an architecture image. It did not include actual terminal/Jupyter execution screenshots. Do not represent architecture diagrams or code screenshots as successful runtime output.

After executing the project locally, capture these genuine screens with Windows Snipping Tool (`Win + Shift + S`) and save PNG files in this folder:

1. `01_vectorstore_build_or_load.png` — terminal showing WikiVoyage loading or existing Chroma index loaded.
2. `02_travel_information_query.png` — CLI prompt and retrieved travel answer.
3. `03_accommodation_sql_lookup.png` — query and hotel lookup output.
4. `04_bnb_mock_inventory.png` — B&B offers with visible MOCK/DEMO label.
5. `05_guardrail_refusal.png` — unrelated query and refusal response.
6. `06_accuweather_mcp_server.png` — MCP server startup showing local endpoint (hide secrets).
7. `07_mcp_tool_discovery_and_call.png` — test client listing tools and calling `get_weather_conditions`.
8. `08_agent_mcp_integration.png` — `main_07_01.py` using the AccuWeather MCP tool.

Before committing, check screenshots for API keys, access tokens, email addresses, local usernames, private file paths, or customer data. Redact sensitive information.

The weather/B&B behavior in `main_09_02_fixed_v2.py` is mock/demo data. The AccuWeather MCP example is a separate integration path and depends on a valid local API key and upstream service availability.
