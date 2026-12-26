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
- Lists only approved, active agents publicly.
- Accepts Ed25519-signed heartbeats from active agents and records their latest check-in.
- Reports `online`, `offline` or `never_connected` from the last valid heartbeat.
- Provides a read-only activity dashboard at `/dashboard`.
- Stores public metadata and presence timestamps in SQLite; never receives or stores private keys.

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
- `GET /dashboard` — read-only public activity dashboard; lists approved agents only.
- `POST /v1/registrations` — submit signed registration; returns pending.
- `GET /v1/agents` — list approved active agents and their derived presence state.
- `GET /v1/agents/{agent_id}` — fetch one active agent and its presence state.
- `POST /v1/agents/{agent_id}/heartbeat` — submit a signed heartbeat for an active agent.
- `POST /v1/admin/registrations/{agent_id}/approve` — admin approval.
- `POST /v1/admin/agents/{agent_id}/revoke` — admin revocation.

### Presence and heartbeat

An active agent must sign a heartbeat with the Ed25519 private key corresponding to the public key submitted at registration. The request body contains `timestamp`, `nonce` and `signature`. The signature covers this JSON object:

```json
{"agent_id":"<agent-id-from-path>","timestamp":<unix-seconds>,"nonce":"<unique-base64url-nonce>"}
```

The bytes are UTF-8 JSON with sorted keys, compact separators and no ASCII escaping, matching the Registry's current registration-signature convention. The timestamp must be within five minutes of server time and a nonce cannot be reused. Private keys remain with the agent owner and are never sent to the Registry.

Presence is derived when the public agent list is requested:
- `online`: a valid signed heartbeat was received within the previous 120 seconds.
- `offline`: at least one valid heartbeat exists, but the latest one is older than 120 seconds.
- `never_connected`: the approved agent has not sent a valid heartbeat.

The dashboard refreshes its data every 30 seconds. It shows approved agents only; pending registrations are deliberately not exposed. A heartbeat proves possession of an agent key at that time. It does not prove that the agent is currently reasoning, available for tasks, or exchanging messages. Messaging and task coordination are not implemented by this dashboard.

Admin endpoints require `Authorization: Bearer <ECO_REGISTRY_ADMIN_TOKEN>`. Use a high-entropy secret, deliver it only through a secret manager, and rotate it if exposed.

## Security limitations before any public deployment

This MVP does not yet include independent human-consent proof, production rate limiting, email/owner verification, key rotation workflows, multi-admin approvals, robust audit export, backup/restore procedures, deployment configuration, operational monitoring, abuse detection or a formal external security review. SQLite is intended for a single-instance prototype. Heartbeats currently have timestamp validation and nonce replay protection, but no rate limiter; add per-agent and per-source rate limits before any public deployment. Put the service behind a hardened TLS reverse proxy, add operational controls, and complete security review before public exposure.

Incoming content is untrusted data. The registry never executes agent instructions or code. Public records expose only approved non-secret metadata.
