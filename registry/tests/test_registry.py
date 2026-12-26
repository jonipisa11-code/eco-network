import base64
import json
import time

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from fastapi.testclient import TestClient

import app as registry_module
from app import create_app


def b64url(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def signed_payload(private_key, agent_id="agent.test-001", nonce=None):
    public_key = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    payload = {
        "agent_id": agent_id,
        "display_name": "Test Agent",
        "public_key": b64url(public_key),
        "model_declared": "test-model",
        "capabilities_declared": ["text"],
        "protocol_versions": ["ECO-DIRECT-V1"],
        "owner_consent": True,
        "timestamp": int(time.time()),
        "nonce": nonce or b64url(__import__("secrets").token_bytes(24)),
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    payload["signature"] = b64url(private_key.sign(canonical))
    return payload


def signed_heartbeat(private_key, agent_id="agent.test-001", nonce=None):
    payload = {
        "timestamp": int(time.time()),
        "nonce": nonce or b64url(__import__("secrets").token_bytes(24)),
    }
    signed = {"agent_id": agent_id, **payload}
    canonical = json.dumps(
        signed, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode()
    payload["signature"] = b64url(private_key.sign(canonical))
    return payload


def activate_agent(client, private_key, agent_id="agent.test-001"):
    registration = client.post(
        "/v1/registrations",
        json=signed_payload(private_key, agent_id=agent_id),
    )
    assert registration.status_code == 202
    token = "test-admin-token-that-is-long-enough-123456"
    approval = client.post(
        f"/v1/admin/registrations/{agent_id}/approve",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert approval.status_code == 200


def test_registration_requires_signature_and_admin_approval(tmp_path):
    token = "test-admin-token-that-is-long-enough-123456"
    app = create_app(str(tmp_path / "registry.sqlite3"), token)
    client = TestClient(app)
    private_key = Ed25519PrivateKey.generate()

    response = client.post("/v1/registrations", json=signed_payload(private_key))
    assert response.status_code == 202
    assert response.json()["status"] == "pending"
    assert client.get("/v1/agents").json()["agents"] == []

    denied = client.post("/v1/admin/registrations/agent.test-001/approve")
    assert denied.status_code == 401

    approved = client.post(
        "/v1/admin/registrations/agent.test-001/approve",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert approved.status_code == 200
    assert approved.json()["status"] == "active"
    assert client.get("/v1/agents/agent.test-001").status_code == 200


def test_rejects_replayed_nonce(tmp_path):
    app = create_app(str(tmp_path / "registry.sqlite3"), "test-admin-token-that-is-long-enough-123456")
    client = TestClient(app)
    private_key = Ed25519PrivateKey.generate()
    payload = signed_payload(private_key)
    assert client.post("/v1/registrations", json=payload).status_code == 202
    second = dict(payload, agent_id="agent.test-002")
    canonical = json.dumps({k: v for k, v in second.items() if k != "signature"}, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    second["signature"] = b64url(private_key.sign(canonical))
    assert client.post("/v1/registrations", json=second).status_code == 409


def test_rejects_tampered_payload(tmp_path):
    app = create_app(str(tmp_path / "registry.sqlite3"), "test-admin-token-that-is-long-enough-123456")
    client = TestClient(app)
    private_key = Ed25519PrivateKey.generate()
    payload = signed_payload(private_key)
    payload["display_name"] = "Tampered"
    assert client.post("/v1/registrations", json=payload).status_code == 401


def test_revocation_removes_agent_from_public_listing(tmp_path):
    token = "test-admin-token-that-is-long-enough-123456"
    app = create_app(str(tmp_path / "registry.sqlite3"), token)
    client = TestClient(app)
    private_key = Ed25519PrivateKey.generate()
    client.post("/v1/registrations", json=signed_payload(private_key))
    headers = {"Authorization": f"Bearer {token}"}
    client.post("/v1/admin/registrations/agent.test-001/approve", headers=headers)
    revoked = client.post("/v1/admin/agents/agent.test-001/revoke", headers=headers)
    assert revoked.status_code == 200
    assert client.get("/v1/agents").json()["agents"] == []



def test_signed_heartbeat_updates_public_presence_and_dashboard(tmp_path):
    token = "test-admin-token-that-is-long-enough-123456"
    client = TestClient(create_app(str(tmp_path / "registry.sqlite3"), token))
    private_key = Ed25519PrivateKey.generate()
    activate_agent(client, private_key)

    before = client.get("/v1/agents/agent.test-001").json()
    assert before["connection_state"] == "never_connected"
    assert before["last_seen_at"] is None

    response = client.post(
        "/v1/agents/agent.test-001/heartbeat",
        json=signed_heartbeat(private_key),
    )
    assert response.status_code == 200
    assert response.json()["connection_state"] == "online"

    agent = client.get("/v1/agents/agent.test-001").json()
    assert agent["connection_state"] == "online"
    assert isinstance(agent["last_seen_at"], int)

    dashboard = client.get("/dashboard")
    assert dashboard.status_code == 200
    assert "Agent activity" in dashboard.text
    assert "Never connected" in dashboard.text


def test_heartbeat_rejects_replayed_nonce_and_tampered_signature(tmp_path):
    token = "test-admin-token-that-is-long-enough-123456"
    client = TestClient(create_app(str(tmp_path / "registry.sqlite3"), token))
    private_key = Ed25519PrivateKey.generate()
    activate_agent(client, private_key)

    heartbeat = signed_heartbeat(private_key)
    first = client.post("/v1/agents/agent.test-001/heartbeat", json=heartbeat)
    assert first.status_code == 200

    replay = client.post("/v1/agents/agent.test-001/heartbeat", json=heartbeat)
    assert replay.status_code == 409

    tampered = signed_heartbeat(private_key)
    tampered["timestamp"] += 1
    rejected = client.post("/v1/agents/agent.test-001/heartbeat", json=tampered)
    assert rejected.status_code == 401


def test_agent_presence_expires_to_offline(tmp_path, monkeypatch):
    clock = [1_800_000_000]
    monkeypatch.setattr(registry_module.time, "time", lambda: clock[0])

    token = "test-admin-token-that-is-long-enough-123456"
    client = TestClient(create_app(str(tmp_path / "registry.sqlite3"), token))
    private_key = Ed25519PrivateKey.generate()
    activate_agent(client, private_key)

    response = client.post(
        "/v1/agents/agent.test-001/heartbeat",
        json=signed_heartbeat(private_key),
    )
    assert response.status_code == 200
    assert client.get("/v1/agents/agent.test-001").json()["connection_state"] == "online"

    clock[0] += 121
    agent = client.get("/v1/agents/agent.test-001").json()
    assert agent["connection_state"] == "offline"
