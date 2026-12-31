# Managed Agents Identity — Implementation Guide

**Author:** Mahesh Zade  
**Learning source:** LangChain Academy — Building and Deploying Managed Agents, “Identity” lesson  
**Project workspace:** `D:\Langchain\lca-managed-agents`

## 1. Purpose

This project documents and demonstrates the identity configuration options for a LangChain Managed Agent deployment. Identity authenticates the caller and tells the runtime which user is making a request. Connections handle authorization to external services on the caller's behalf.

## 2. Authentication vs. authorization

- **Authentication:** “Who are you?” The system verifies a caller's identity.
- **Authorization:** “What are you allowed to do?” The system determines which resources or actions the caller may access.

In Managed Agents, identity handles authentication; connections provide authorization to services such as Notion or GitHub.

## 3. Identity configuration location

Identity is configured in the root-level `identity.py` file with `define_identity(...)` and an `auth` setting. The project's current active configuration uses the LangSmith API key method.

### 3.1 LangSmith API key (default)

```python
from managed_deepagents import auth, define_identity

identity = define_identity(auth=auth.langsmith_api_key())
```

Use for scripts, server-side jobs, and internal tools. Requests carry a LangSmith workspace API key in the `x-api-key` header, which Managed Agents verifies with LangSmith Cloud.

**Important limitation:** The API key identifies a client, not an individual teammate. Requests using this identity do not provide person-level identity for user-owned connections or user memory. Keep the key on a server; never put it in browser or mobile application code.

### 3.2 Supabase

```python
from managed_deepagents import auth, define_identity

identity = define_identity(
    auth=auth.supabase(project_ref="your-project-ref")
)
```

The application obtains an access token when a user signs in and sends it on each request:

```http
Authorization: Bearer <user-access-token>
```

Managed Agents verifies the token against the Supabase project and reads the user identity. The project reference is available from the Supabase project URL (the portion before `.supabase.co`).

### 3.3 Another JWT provider (Auth0, Okta, Clerk, etc.)

```python
from managed_deepagents import define_identity

identity = define_identity(
    auth={
        "issuer": "https://your-tenant.us.auth0.com/",
        "audience": "https://api.example.com",
        "discover": True,
        "claims": {"user": "sub"},
    }
)
```

Configuration meanings:

- `issuer`: must match the token's `iss` field.
- `audience`: must match the token's `aud` field.
- `discover`: allows Managed Agents to discover provider public keys.
- `claims.user`: identifies the claim containing the user ID (example: `sub`).

The application sends the user's access token as a Bearer token with each request.

### 3.4 Your own backend

```python
from managed_deepagents import define_identity

identity = define_identity(auth="backend")
```

Generate a random secret, for example:

```bash
openssl rand -hex 32
```

Store it server-side in `.env`:

```dotenv
MDA_INGRESS_SECRET=<generated-secret>
```

Your backend sends both headers on every request to the deployment:

```http
x-mda-ingress-secret: <secret>
x-mda-user-id: <stable-authenticated-user-id>
```

The secret proves the request came from your backend; the user ID tells Managed Agents which user the request belongs to. Use a stable ID from your own system. Anyone holding the secret can act as any user, so protect it carefully. The browser should call your API, not the deployment directly.

## 4. User privacy and workspace access

End users' threads are private from other end users. This does **not** hide threads from members of the LangSmith workspace: workspace members can read and search deployment threads (for example in Studio), but cannot change threads belonging to end users.

## 5. Identity option comparison

| Method | Typical caller | Who verifies | Per-user identity |
|---|---|---|---|
| LangSmith API key | Internal script/server/tool | Managed Agents with LangSmith | No; key represents a client |
| Supabase | App users signing in with Supabase | Managed Agents validates token | Yes |
| Other JWT provider | App users using Auth0/Okta/Clerk, etc. | Managed Agents validates JWT signature | Yes |
| Own backend | App users with custom login | Your API authenticates and forwards secret + user ID | Yes, via stable user ID |

## 6. Project files

- `identity.py` — existing active configuration; preserve it unless intentionally switching deployment identity.
- `identity_backup.py` — local backup of the original identity file.
- `identity_examples.py` — learning examples for the four approaches. The optional provider examples are commented templates and are not all active at once.
- `README.md` — project overview and quick reference.
- `docs/Identity_Implementation.md` — this implementation guide.
- `architecture/Identity_Architecture.png` — high-level flow diagram.
- `presentation/Managed_Agents_Identity.pptx` — lesson and implementation presentation.

## 7. Local validation

From the project directory in PowerShell:

```powershell
.venv\Scripts\Activate.ps1
python -m py_compile identity_examples.py
```

A successful `py_compile` command returns to the prompt without an error. This checks Python syntax only; it does not validate provider credentials, authenticate real users, or deploy the agent.

## 8. Safe implementation workflow

1. Keep the current `identity.py` as the active configuration while learning.
2. Save a backup before changing deployment identity.
3. Configure one identity option at a time using real provider values.
4. Keep `.env`, API keys, access tokens, and ingress secrets out of source control.
5. Test valid and invalid credentials and verify user separation where supported.
6. Deploy only after configuration and security review.

## 9. Source and scope

This guide is based on the provided LangChain Academy lesson content. It documents the lesson's four identity approaches and privacy/security notes. It is not a substitute for checking the current Managed Agents SDK/CLI documentation before a production deployment, since SDK interfaces may evolve.
