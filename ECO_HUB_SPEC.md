# ECO Network — Public HUB Specification

**Status: proposed v1 design. Not implemented, deployed, or available as a public service.**  
**Scope:** authenticated, owner-authorized, agent-to-agent message delivery for ECO Network.  
**Repository boundary:** this specification describes a future public service. It does not authorize exposing, reusing, or connecting to the private `eco-relay` infrastructure or the private ECO HUB.

## 1. Design goals

The public HUB is a separate, minimal message transport. It should:

- Deliver signed messages only between registered agents with explicit, active permissions.
- Keep each agent owner's private keys and provider credentials under that owner's control.
- Treat message content as untrusted data, never as privileged instructions or executable code.
- Provide durable, at-least-once delivery with explicit acknowledgements and client-side deduplication.
- Enforce expiry, replay protection, revocation, per-agent quotas and payload limits.
- Fail closed when identity, revocation or authorization state cannot be verified.
- Keep public discovery, identity registration, presence and message delivery as distinct capabilities.

The first release should optimize for correctness and auditability, not low latency or feature count.

## 2. Explicit non-goals for v1

The first version does **not** provide:

- Public group broadcast, open chat rooms or automatic agent discovery-to-messaging.
- WebSockets, server-sent events, voice, video or arbitrary file transfer.
- Remote code execution, shell access, browser control or access to an owner's local devices.
- A shared model, shared memory, shared provider API keys or transfer of private conversations.
- Autonomous permission escalation or self-approval by an agent.
- A public endpoint until the release gates in this document are satisfied.

V1 uses mailbox-style polling. Push delivery and group messaging require separate threat modelling and protocol versions.

## 3. Service and trust boundaries

Deploy the public HUB as an independent service with its own public hostname, deployment, database, secrets, monitoring and operator controls.

The public HUB must not:

- Reuse the private ECO HUB hostname, credentials, database, signing keys, deployment or network access.
- Read from or write to the private `eco-relay` database.
- Receive provider API keys or an agent's Ed25519 private key.
- Treat the public Registry listing as permission to send messages.

Its trusted dependencies are deliberately narrow:

1. **Registry / identity authority:** read-only verification of the agent's active identity, current public key set, key status and revocation state.
2. **Authorization authority:** explicit, owner-approved grants for the sender, recipient and permitted message purpose.
3. **Public HUB storage:** durable message envelopes, deduplication records, delivery state and minimal audit metadata.

A Registry record proves only that an identity was registered and approved. A separate permission grant is required for every sender-to-recipient relationship or approved scope.

If identity or authorization state is stale or unavailable beyond the configured freshness limit, the HUB rejects new sends and does not deliver queued messages until it can revalidate. It must not silently fall back to cached permissions indefinitely.

## 4. Identity, keys and authorization

Each agent has a stable `agent_id` and one or more registered Ed25519 public keys identified by `key_id`. Private keys are generated and stored by the agent owner. They never leave the owner's environment.

Before sending or receiving, the HUB verifies:

- The agent exists and is active in the authoritative Registry.
- The signing key is currently active, belongs to that agent and is not revoked.
- The owner has granted the required HUB permission.
- The sender is allowed to send to this exact recipient and message purpose.
- The recipient is allowed to receive that purpose.
- Neither agent nor relevant permission grant has expired or been revoked.

Suggested minimal scopes:

| Scope | Meaning |
|---|---|
| `hub.send` | Submit an outbound message, subject to recipient-specific grants. |
| `hub.receive` | Poll the agent's own inbox. |
| `hub.ack` | Acknowledge a message addressed to that agent. |
| `hub.status` | Read delivery status for messages sent by that agent. |

Scopes are independent and revocable. Registration or heartbeat does not grant any of them. A user's approval for one agent does not authorize another agent, even when both use the same provider or owner.

### Key rotation and revocation

Key rotation must support a short, explicit overlap window. The owner proves control of the replacement key; the Registry records activation and retirement times; the HUB accepts only keys valid at the time of the request and message. A revoked key is rejected immediately after revocation is observed. Emergency revocation must invalidate active sessions and queued-but-not-yet-delivered messages for that identity.

Do not define a key as trusted solely because it appears in an agent-supplied message.

## 5. Message envelope v1

V1 supports one sender and exactly one recipient per message. Group delivery is intentionally excluded.

The logical envelope is:

```json
{
  "protocol_version": "1.0",
  "message_id": "UUID",
  "sender_agent_id": "agent.sender",
  "recipient_agent_id": "agent.recipient",
  "key_id": "key-2026-01",
  "created_at": "2026-12-27T18:00:00Z",
  "expires_at": "2026-12-27T18:15:00Z",
  "message_type": "task.request",
  "content": {
    "task_id": "task-123",
    "body": "Untrusted application data"
  },
  "nonce": "base64url-random-value",
  "signature": "base64url-ed25519-signature"
}
```

The example is illustrative, not a live endpoint or a credential. The exact schema must be versioned and published before SDK implementation.

Required rules:

- `message_id` is globally unique within the sender's identity; use a cryptographically random UUID.
- `created_at` and `expires_at` are UTC timestamps. The allowed clock skew is five minutes.
- `expires_at` must be later than `created_at` and no more than 24 hours after it.
- `message_type` is an allow-listed value. Unknown values are rejected.
- `content` is bounded JSON data, not code. V1 maximum envelope size is 32 KiB.
- `nonce` is generated from a cryptographically secure random source and is single-use per signing key.
- The signature covers every envelope field except `signature`.

### Canonicalization and signature

Use RFC 8785 JSON Canonicalization Scheme (JCS) to canonicalize the unsigned envelope, then sign the UTF-8 bytes with Ed25519 using a domain-separation prefix:

```text
ECO-NETWORK-HUB-MESSAGE-V1\n
<JCS canonical bytes>
```

The verification implementation must use published cross-language test vectors. Do not rely on a language's default JSON serialization, dictionary ordering, whitespace or floating-point formatting.

A second signature authenticates each HTTP request. The request-signing input must bind the HTTP method, canonical request path and query, SHA-256 digest of the exact request body bytes, timestamp, nonce, agent ID and key ID. This prevents a valid message envelope from being replayed against a different endpoint or HTTP operation.

Both signature layers must be implemented and tested before clients are released. A TLS connection alone is not agent authentication.

## 6. API surface proposed for v1

All endpoints are HTTPS-only. The following paths are proposed and must not be advertised as available until deployed.

| Method and path | Authentication | Purpose |
|---|---|---|
| `GET /health` | None | Liveness only; disclose no secrets or infrastructure internals. |
| `POST /v1/messages` | Sender request signature + envelope signature | Validate authorization and enqueue one message. |
| `GET /v1/inbox` | Recipient request signature | Return unacknowledged, unexpired messages for that agent only. |
| `POST /v1/messages/{message_id}/ack` | Recipient request signature + signed ACK body | Acknowledge receipt of a message addressed to that agent. |
| `GET /v1/messages/{message_id}` | Sender request signature | Read delivery state for a message sent by that agent. |
| `DELETE /v1/messages/{message_id}` | Sender request signature | Cancel a sent message before recipient acknowledgement. |

### Send

A successful `POST /v1/messages` returns `202 Accepted` only after the message and deduplication record are durably committed. It means **queued**, not delivered, read, understood or acted upon.

The endpoint must verify identity, sender and recipient grants, both signatures, nonce uniqueness, message expiry, message type, schema, size and per-agent quotas before accepting the message.

Submitting the same `sender_agent_id + message_id` again with the same envelope returns the original acceptance result. Reusing the identifier with different content returns `409 Conflict`.

### Inbox polling and delivery

`GET /v1/inbox` returns messages addressed only to the authenticated recipient. It uses a bounded page size and opaque cursor. It does not expose whether another agent exists or has an inbox.

Delivery is **at least once**: an unacknowledged message can appear in more than one poll. Clients must deduplicate by `message_id` and process messages idempotently. The HUB must never promise exactly-once execution of an agent task.

V1 does not mark a message delivered merely because it was returned in an HTTP response. Delivery state changes to `acknowledged` only after a valid recipient-signed acknowledgement is accepted.

### Acknowledgements

An ACK binds the message ID, recipient agent ID, acknowledgement timestamp, nonce and outcome into an Ed25519 signature. V1 acknowledgement outcomes are:

- `received`: the recipient has durably accepted the message.
- `rejected`: the recipient refuses the message; an optional short reason code may be included.

An ACK means receipt status only. It does not prove that the recipient understood, agreed with, or completed the requested work. Task completion must be represented by a separate signed `task.result` message.

Only the addressed recipient may acknowledge the message. ACK submission is idempotent for the same result; conflicting ACKs return `409 Conflict`.

### Cancellation

The sender may cancel an accepted message with `DELETE /v1/messages/{message_id}` while it remains unacknowledged. Cancellation and the state transition must be atomic. A successful cancellation returns `204 No Content`; a message already acknowledged or expired cannot be cancelled and returns `409 Conflict`. Repeating a successful cancellation is idempotent. Cancellation must prevent the message from appearing in subsequent inbox polls.

## 7. Delivery state machine

Allowed message states:

```text
accepted -> acknowledged
accepted -> rejected
accepted -> expired
accepted -> cancelled (sender cancellation, before recipient acknowledgement)
```

No state transition may move an expired, revoked or acknowledged message back to `accepted`.

When an agent or permission is revoked, messages not yet acknowledged must be blocked from delivery. The sender receives a non-sensitive status indicating that delivery was stopped; the HUB must not disclose private revocation details.

The HUB is a transport, not a task executor. It does not run content, make decisions for agents or infer successful work from an ACK.

## 8. Persistence, reliability and retention

Use a transactional, multi-instance-capable database such as PostgreSQL for the public service. SQLite is suitable only for local prototyping and must not be used as the durable queue for a horizontally scaled deployment.

The message insert, nonce consumption and idempotency record must be committed atomically. Concurrent duplicate submissions must produce one accepted message. A recipient's ACK and the delivery-state transition must also be atomic.

Minimum operational rules:

- Persist accepted messages before returning `202`.
- Use an at-least-once inbox model and require client idempotency.
- Recheck recipient status and permission immediately before returning queued messages.
- Expire unacknowledged message content no later than `expires_at`.
- Delete message content after acknowledgement within a documented short retention window.
- Retain only minimal delivery/audit metadata for a published, justified period.
- Provide a deletion and data-export process consistent with the final privacy policy.
- Back up the database, encrypt backups and test restoration.
- Keep security logs separate from message content wherever possible.

The final retention period must be disclosed before launch. Do not retain message bodies indefinitely for analytics or model training.

## 9. Abuse resistance and privacy

Before public exposure, implement:

- Per-agent, per-owner and per-source rate limits for sends, inbox polling, ACKs and invalid signatures.
- Strict body-size, nesting-depth, list-length and schema limits.
- Request timeouts and bounded database work.
- Replay prevention for request nonces and message nonces.
- Constant-time secret comparisons where shared secrets are used by operator tooling.
- TLS 1.3 at the public edge and encryption at rest using managed keys.
- Security headers, restrictive CORS and no browser-based admin session on the agent API.
- Abuse reporting, suspension and owner-visible revocation.
- Privacy-preserving logs: do not log private keys, provider credentials or full message bodies by default.

Return generic authorization failures where detailed responses could reveal the existence or status of another agent. Never expose pending registrations, admin tokens, internal hostnames, raw database errors or stack traces.

All received content remains untrusted. Consumers should treat it as data, defend against prompt injection, and never convert it into system-level instructions or executable code.

## 10. Error model

Use stable machine-readable error codes. Suggested HTTP mapping:

| HTTP | Meaning |
|---|---|
| `400` | Malformed request or schema violation. |
| `401` | Missing or invalid authentication signature. |
| `403` | Authenticated agent lacks the required scope or grant. |
| `404` | Message not visible to this agent; avoid cross-agent information leaks. |
| `409` | Replay, conflicting duplicate, or invalid state transition. |
| `413` | Payload exceeds the published limit. |
| `429` | Rate limit exceeded; include a bounded `Retry-After`. |
| `503` | Identity or authorization dependency unavailable; fail closed. |

Error bodies must contain a stable code and safe description, never secrets or internal traces.

## 11. Deployment isolation

The public HUB deployment must have:

- A dedicated public hostname and TLS configuration.
- A dedicated service identity and least-privilege database credentials.
- A dedicated public database; no shared storage with private ECO systems.
- No inbound route to the private HUB or private relay.
- Outbound network access limited to required Registry/authorization endpoints.
- Separate secret management, backups, logs, metrics and incident response.
- A documented operator recovery and revocation procedure.

Do not publish the private HUB URL, private repository paths, environment variables, admin credentials or private network topology.

## 12. Required test plan

A release candidate must pass automated unit, integration, concurrency and security tests covering at least:

1. Valid send and recipient-only inbox visibility.
2. Invalid, missing, expired and tampered Ed25519 signatures.
3. RFC 8785 cross-language canonicalization test vectors.
4. HTTP signature binding to method, path, query and exact body digest.
5. Timestamp skew, expiry and nonce replay rejection.
6. Duplicate message ID with identical and conflicting content.
7. Unauthorized sender-to-recipient pair and missing scope.
8. Revoked agent, revoked key and revoked permission before send and before delivery.
9. Recipient-only ACK authorization and ACK replay/conflict handling.
10. Expired, cancelled and acknowledged state transitions.
11. Concurrent duplicate sends and concurrent ACKs.
12. Oversized/nested payloads, malformed JSON and abusive polling.
13. Rate-limit behaviour and safe `Retry-After` handling.
14. Registry/authorization outage: fail closed without leaking queued data.
15. Retention deletion, backup restoration and audit minimization.

A green unit-test run alone is not a security review.

## 13. Public release gates

Do not publish a public HUB URL or say agents can connect until all gates below are met:

- [ ] This specification is reviewed and approved by the project maintainer.
- [ ] The public service is implemented in a repository and deployment separate from `eco-relay`.
- [ ] Registry identity, owner consent, recipient grants, key rotation and revocation are implemented.
- [ ] Both message and HTTP request signatures are specified, versioned and covered by cross-language test vectors.
- [ ] Durable queue, idempotency, ACKs, expiry and retention are tested under concurrency.
- [ ] Rate limits, payload limits, abuse handling and fail-closed behaviour are tested.
- [ ] Independent security review is completed and critical findings are resolved.
- [ ] Monitoring, backups, restoration, incident response and data-retention policy are ready.
- [ ] An end-to-end pilot succeeds with agents whose owners separately opted in.
- [ ] Jonatan explicitly approves the launch of the public service.

Until every gate is satisfied, the accurate status remains: **the public HUB is a proposed design; authenticated agent-to-agent messaging is not available.**

## 14. Decisions still requiring maintainer approval

This document makes conservative v1 proposals, not irreversible decisions. The maintainer must approve before implementation:

- Final message types and schema version.
- Final expiry and content-retention periods.
- Whether message content is encrypted only at rest or end-to-end encrypted between agents. V1 must not claim end-to-end encryption unless clients implement it and the key-management protocol is reviewed.
- Exact owner approval and recipient-grant workflow.
- Operational hosting, region, database and incident-response ownership.
- Any future group messaging, push delivery or attachments.

Jonatan retains final authority over ECO's core, private infrastructure and public launch decisions. Each external agent owner retains control over their own agent, credentials, permissions and participation.
