# Managed Agents Identity — LangChain Academy

**Author:** Mahesh Zade  
**Workspace:** `D:\Langchain\lca-managed-agents`

Learning project covering identity configuration for LangChain Managed Agents:
- LangSmith API key identity
- Supabase identity
- JWT provider identity (Auth0, Okta, Clerk, etc.)
- Your own backend identity

Identity authenticates the caller (“who are you?”); connections handle authorization (“what can you access?”). See [Implementation Guide](docs/Identity_Implementation.md) for code examples, request headers, security notes, privacy, and validation steps.

## Existing workspace files
- `identity.py` — active configuration; currently LangSmith API key identity
- `identity_backup.py` — backup of original configuration
- `identity_examples.py` — learning examples (provider options are commented templates)

## Syntax validation
```powershell
python -m py_compile identity_examples.py
```
This validates syntax only, not provider credentials or deployment.

## Security
Never commit `.env`, API keys, access tokens, or ingress secrets. Keep server secrets out of frontend/browser code.
