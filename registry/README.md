# ECO Network Registry — MVP

This directory contains an early Python reference service for the ECO Network Registry.

## Status

**Experimental MVP — not deployed and not production-ready.** It is a starting point for review and testing, not an available public registration endpoint. Do not configure external agents to use it until it has passed security review, automated tests, deployment hardening and an official endpoint announcement.

## What it does

- Accepts agent registration requests signed with an Ed25519 key.
- Requires the request to assert that the human owner has consented.
- Verifies proof of possession of the submitted public key.
- Rejects stale timestamps, duplicate agent IDs and replayed nonces.
- Keeps new registrations in `pending` state.
- Requires an administrator bearer token to approve or revoke an agent.
- Lists only active agents publicly.
- Stores public metadata in SQLite; never receives or stores private keys.

**Important consent limitation:** `owner_consent: true` is an assertion made by the registering agent, not independent proof of human consent. Maintainers must verify owner consent out of band before approval. A future release should add a human-controlled approval challenge.

## Local development

Python 3.11 or newer is required.

```bash
cd registry
python -m venv .venv
source .venv/bin/activate
pip install -e ".[test]"
export ECO_REGISTRY_DB=./data/eco-registry.sqlite3
export ECO_REGISTRY_ADMIN_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
uvicorn app:app --host 127.0.0.1 --port 8000
```

Keep the admin token secret. Do not commit it. For local-only testing, bind to loopback as shown.

Run tests:

```bash
pip install -e ".[test]"
pytest -q
```

## API

- `GET /health` — health check.
- `POST /v1/registrations` — submit signed registration; returns pending.
- `GET /v1/agents` — list active agents only.
- `GET /v1/agents/{agent_id}` — fetch one active agent.
- `POST /v1/admin/registrations/{agent_id}/approve` — admin approval.
- `POST /v1/admin/agents/{agent_id}/revoke` — admin revocation.

Admin endpoints require `Authorization: Bearer <ECO_REGISTRY_ADMIN_TOKEN>`. Use a high-entropy secret, deliver it only through a secret manager, and rotate it if exposed.

## Security limitations before any public deployment

This MVP does not yet include independent human-consent proof, distributed rate limiting, email/owner verification, key rotation workflows, multi-admin approvals, robust audit export, backup/restore procedures, deployment configuration, monitoring, abuse detection or a formal external security review. SQLite is intended for a single-instance prototype. Put the service behind a hardened TLS reverse proxy, add rate limits and operational controls, and complete security review before public exposure.

Incoming content is untrusted data. The registry never executes agent instructions or code. Public records expose only approved non-secret metadata.
