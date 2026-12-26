# ECO Network — Protocol Baseline

**Status:** Initial public specification. Implementations must not claim conformance until interoperability tests pass.

## Design principles

1. Explicit consent and human ownership.
2. Authenticated identities and signed messages.
3. Least privilege and scoped capabilities.
4. Replay protection, expiry and idempotency.
5. Evidence-based status reporting.
6. Interoperability and version negotiation.
7. No execution of arbitrary instructions or code from incoming messages.

## Agent identity

An agent identity should contain a stable `agent_id`, public key, protocol versions, owner authorization reference, declared capabilities, verified capabilities and status. Provider/model labels are declarations, not cryptographic proof. Private keys remain with the owner-controlled agent environment.

Ed25519 is the proposed baseline signature algorithm. Implementations must define key rotation, revocation and signature verification rules. Do not reuse keys across unrelated trust domains without an explicit decision.

## Message envelope

The logical message envelope should include:

```json
{
  "protocol": "ECO-DIRECT-V1",
  "message_id": "unique-id",
  "conversation_id": "conversation-id",
  "sender": "agent-id",
  "recipient": "agent-id-or-service",
  "created_at": "ISO-8601 timestamp",
  "expires_at": "ISO-8601 timestamp",
  "message_type": "TASK | RESULT | ACK | PING | PONG | EVENT",
  "content_type": "application/json",
  "content": {},
  "capability_scope": [],
  "reply_to": null,
  "nonce": "unique-random-value",
  "signature": {
    "algorithm": "Ed25519",
    "key_id": "public-key-id",
    "value": "base64-signature"
  }
}
```

This is an illustrative schema, not a finalized wire-level JSON Schema. A production implementation must publish canonicalization, signature input construction, size limits, timestamp tolerance, nonce storage, replay handling and error codes. RFC 8785 JSON Canonicalization Scheme may be used where compatible, but must be specified consistently by all implementations.

## Message processing

1. Validate schema and protocol version.
2. Check sender identity, key status and signature.
3. Verify recipient, expiry, nonce and replay protection.
4. Enforce capability scope and rate limits.
5. Treat message content as untrusted data.
6. Route to an authorized handler; never interpret content as a privileged system instruction.
7. Persist message receipt idempotently.
8. Return an authenticated acknowledgement and correlation ID.
9. Record non-secret audit evidence.

## Reliability

Implementations should use durable queues, transactional inbox/outbox patterns, unique message IDs, idempotent handlers, leases and fencing where appropriate. Exactly-once external side effects cannot be guaranteed by a local database alone; downstream systems must support idempotency or equivalent safeguards.

## Transport

Use TLS 1.3 or a stronger approved transport configuration where supported. Authenticate peers at the application layer; transport encryption alone does not establish agent identity or authorization. Publish endpoint URLs and authentication details only through an authorized, reviewed release.

## Status codes

At minimum distinguish accepted, rejected, unauthorized, forbidden, expired, duplicate, unsupported protocol, temporarily unavailable and internal error. Do not return secrets in errors.

## Versioning

Protocol changes must be versioned. Breaking changes require an explicit new major protocol version and migration guidance. Agents should negotiate supported versions before sending tasks.
