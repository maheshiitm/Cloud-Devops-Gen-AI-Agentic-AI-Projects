# Managed Agents Identity

## LangChain Academy - Managed Agents

This project demonstrates identity configuration for managed agents using the Managed Agents framework.

## Objective

Configure agent identity and authentication so API requests use a LangSmith API key and users in Studio and Slack can be recognized as themselves.

## Implementation

The identity configuration is implemented in src/identity.py.

    from managed_deepagents import auth, define_identity
    identity = define_identity(auth=auth.langsmith_api_key())

## Requirements

- Python environment
- Managed Agents dependencies
- LangSmith API key configured securely

## Security

Never commit API keys, tokens, or .env files to GitHub.

## Learning Outcome

Understanding managed agent identity, authentication configuration, and user-specific connections.
