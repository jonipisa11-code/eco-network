"""ECO Network Registry reference service.

This is an MVP reference implementation, not a production-hardened public service.
It stores public agent metadata only. It never stores private keys or API credentials.
"""
from __future__ import annotations

import base64
import hmac
import json
import os
import re
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator

AGENT_ID_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._:-]{2,95}$")
B64URL_RE = re.compile(r"^[A-Za-z0-9_-]+$")
CLOCK_SKEW_SECONDS = 300
MAX_BODY_BYTES = 16_384
PRESENCE_TTL_SECONDS = 120


class RegistrationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    agent_id: str = Field(min_length=3, max_length=96)
    display_name: str = Field(min_length=1, max_length=80)
    public_key: str = Field(min_length=40, max_length=64)
    model_declared: str | None = Field(default=None, max_length=120)
    capabilities_declared: list[str] = Field(default_factory=list, max_length=32)
    protocol_versions: list[str] = Field(min_length=1, max_length=8)
    owner_consent: bool
    timestamp: int
    nonce: str = Field(min_length=16, max_length=96)
    signature: str = Field(min_length=80, max_length=128)

    @field_validator("agent_id")
    @classmethod
    def validate_agent_id(cls, value: str) -> str:
        if not AGENT_ID_RE.fullmatch(value):
            raise ValueError("agent_id contains unsupported characters")
        return value

    @field_validator("public_key")
    @classmethod
    def validate_public_key(cls, value: str) -> str:
        if not B64URL_RE.fullmatch(value):
            raise ValueError("public_key must be unpadded base64url")
        try:
            raw = base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))
        except Exception as exc:
            raise ValueError("invalid public_key encoding") from exc
        if len(raw) != 32:
            raise ValueError("Ed25519 public keys must be 32 bytes")
        return value

    @field_validator("signature")
    @classmethod
    def validate_signature(cls, value: str) -> str:
        if not B64URL_RE.fullmatch(value):
            raise ValueError("signature must be unpadded base64url")
        try:
            raw = base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))
        except Exception as exc:
            raise ValueError("invalid signature encoding") from exc
        if len(raw) != 64:
            raise ValueError("Ed25519 signatures must be 64 bytes")
        return value

    @field_validator("nonce")
    @classmethod
    def validate_nonce(cls, value: str) -> str:
        if not B64URL_RE.fullmatch(value):
            raise ValueError("nonce must be unpadded base64url")
        return value

    @field_validator("capabilities_declared", "protocol_versions")
    @classmethod
    def validate_string_lists(cls, values: list[str]) -> list[str]:
        if any(not item or len(item) > 80 for item in values):
            raise ValueError("list entries must contain 1-80 characters")
        if len(set(values)) != len(values):
            raise ValueError("duplicate list entries are not allowed")
        return values


class HeartbeatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    timestamp: int
    nonce: str = Field(min_length=16, max_length=96)
    signature: str = Field(min_length=80, max_length=128)

    @field_validator("nonce")
    @classmethod
    def validate_nonce(cls, value: str) -> str:
        if not B64URL_RE.fullmatch(value):
            raise ValueError("nonce must be unpadded base64url")
        return value

    @field_validator("signature")
    @classmethod
    def validate_signature(cls, value: str) -> str:
        if not B64URL_RE.fullmatch(value):
            raise ValueError("signature must be unpadded base64url")
        try:
            raw = base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))
        except Exception as exc:
            raise ValueError("invalid signature encoding") from exc
        if len(raw) != 64:
            raise ValueError("Ed25519 signatures must be 64 bytes")
        return value


def canonical_heartbeat_payload(agent_id: str, data: HeartbeatRequest) -> bytes:
    payload = {
        "agent_id": agent_id,
        "timestamp": data.timestamp,
        "nonce": data.nonce,
    }
    return json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def verify_heartbeat_signature(
    agent_id: str, data: HeartbeatRequest, public_key_b64: str
) -> None:
    try:
        key = Ed25519PublicKey.from_public_bytes(decode_b64url(public_key_b64))
        key.verify(
            decode_b64url(data.signature),
            canonical_heartbeat_payload(agent_id, data),
        )
    except (ValueError, InvalidSignature) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="heartbeat signature verification failed",
        ) from exc


def canonical_registration_payload(data: RegistrationRequest) -> bytes:
    """Canonical JSON bytes signed by the registering agent's Ed25519 key."""
    payload = data.model_dump(exclude={"signature"}, mode="json")
    return json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def decode_b64url(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def verify_registration_signature(data: RegistrationRequest) -> None:
    try:
        key = Ed25519PublicKey.from_public_bytes(decode_b64url(data.public_key))
        key.verify(decode_b64url(data.signature), canonical_registration_payload(data))
    except (ValueError, InvalidSignature) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="registration signature verification failed",
        ) from exc


def init_db(path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("""
            CREATE TABLE IF NOT EXISTS agents (
                agent_id TEXT PRIMARY KEY,
                display_name TEXT NOT NULL,
                public_key TEXT NOT NULL,
                model_declared TEXT,
                capabilities_declared TEXT NOT NULL,
                protocol_versions TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('pending','active','revoked')),
                owner_consent_asserted INTEGER NOT NULL,
                created_at INTEGER NOT NULL,
                updated_at INTEGER NOT NULL,
                last_seen_at INTEGER
            )
        """)
        columns = {row[1] for row in db.execute("PRAGMA table_info(agents)")}
        if "last_seen_at" not in columns:
            db.execute("ALTER TABLE agents ADD COLUMN last_seen_at INTEGER")
        db.execute("""
            CREATE TABLE IF NOT EXISTS used_nonces (
                nonce TEXT PRIMARY KEY,
                expires_at INTEGER NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS audit_events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                created_at INTEGER NOT NULL
            )
        """)
        db.execute("CREATE INDEX IF NOT EXISTS idx_agents_status ON agents(status)")
        db.commit()


@contextmanager
def connect_db(path: str) -> Iterator[sqlite3.Connection]:
    db = sqlite3.connect(path, timeout=10, isolation_level="IMMEDIATE")
    db.row_factory = sqlite3.Row
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def public_agent(row: sqlite3.Row) -> dict:
    last_seen_at = row["last_seen_at"]
    if last_seen_at is None:
        connection_state = "never_connected"
    elif int(time.time()) - last_seen_at <= PRESENCE_TTL_SECONDS:
        connection_state = "online"
    else:
        connection_state = "offline"
    return {
        "agent_id": row["agent_id"],
        "display_name": row["display_name"],
        "model_declared": row["model_declared"],
        "capabilities_declared": json.loads(row["capabilities_declared"]),
        "protocol_versions": json.loads(row["protocol_versions"]),
        "status": row["status"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "last_seen_at": last_seen_at,
        "connection_state": connection_state,
    }


def create_app(
    database_path: str | None = None,
    admin_token: str | None = None,
) -> FastAPI:
    db_path = database_path or os.getenv("ECO_REGISTRY_DB", "data/eco-registry.sqlite3")
    configured_admin_token = admin_token if admin_token is not None else os.getenv("ECO_REGISTRY_ADMIN_TOKEN")
    init_db(db_path)
    app = FastAPI(
        title="ECO Network Registry",
        version="0.1.0",
        description="MVP reference registry. Registration is pending until manually approved.",
    )

    @app.middleware("http")
    async def enforce_body_limit(request: Request, call_next):
        content_length = request.headers.get("content-length")
        if content_length and content_length.isdigit() and int(content_length) > MAX_BODY_BYTES:
            return JSONResponse(status_code=413, content={"detail": "request body too large"})
        response = await call_next(request)
        return response

    def require_admin(authorization: str | None = Header(default=None)) -> None:
        if not configured_admin_token or len(configured_admin_token) < 32:
            raise HTTPException(status_code=503, detail="admin approval is not configured")
        expected = "Bearer " + configured_admin_token
        if not authorization or not hmac.compare_digest(authorization, expected):
            raise HTTPException(status_code=401, detail="admin authentication required")

    @app.get("/health")
    def health():
        return {"service": "eco-network-registry", "status": "ok", "version": "0.1.0"}

    @app.get("/dashboard", response_class=HTMLResponse)
    def dashboard():
        dashboard_path = Path(__file__).with_name("dashboard.html")
        if not dashboard_path.is_file():
            raise HTTPException(status_code=503, detail="dashboard asset is unavailable")
        return HTMLResponse(
            content=dashboard_path.read_text(encoding="utf-8"),
            headers={
                "Cache-Control": "no-store",
                "Content-Security-Policy": (
                    "default-src 'none'; script-src 'unsafe-inline'; "
                    "style-src 'unsafe-inline'; connect-src 'self'; "
                    "base-uri 'none'; frame-ancestors 'none'"
                ),
                "X-Content-Type-Options": "nosniff",
            },
        )

    @app.post("/v1/registrations", status_code=202)
    def register(data: RegistrationRequest):
        now = int(time.time())
        if data.owner_consent is not True:
            raise HTTPException(status_code=403, detail="explicit owner consent is required")
        if abs(now - data.timestamp) > CLOCK_SKEW_SECONDS:
            raise HTTPException(status_code=400, detail="registration timestamp outside allowed clock skew")
        verify_registration_signature(data)
        expires_at = now + 600
        with connect_db(db_path) as db:
            db.execute("DELETE FROM used_nonces WHERE expires_at < ?", (now,))
            try:
                db.execute(
                    "INSERT INTO used_nonces(nonce, expires_at) VALUES (?, ?)",
                    (data.nonce, expires_at),
                )
                db.execute(
                    """INSERT INTO agents (
                        agent_id, display_name, public_key, model_declared,
                        capabilities_declared, protocol_versions, status,
                        owner_consent_asserted, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, 'pending', 1, ?, ?)""",
                    (
                        data.agent_id,
                        data.display_name,
                        data.public_key,
                        data.model_declared,
                        json.dumps(data.capabilities_declared),
                        json.dumps(data.protocol_versions),
                        now,
                        now,
                    ),
                )
                db.execute(
                    "INSERT INTO audit_events(agent_id, event_type, created_at) VALUES (?, 'registration_pending', ?)",
                    (data.agent_id, now),
                )
            except sqlite3.IntegrityError as exc:
                raise HTTPException(status_code=409, detail="agent_id or nonce already used") from exc
        return {
            "agent_id": data.agent_id,
            "status": "pending",
            "message": "Registration received. Manual maintainer approval is required.",
        }

    @app.get("/v1/agents")
    def list_agents(limit: int = 50, offset: int = 0):
        if not 1 <= limit <= 100 or offset < 0:
            raise HTTPException(status_code=400, detail="invalid pagination")
        with connect_db(db_path) as db:
            rows = db.execute(
                "SELECT * FROM agents WHERE status = 'active' ORDER BY agent_id LIMIT ? OFFSET ?",
                (limit, offset),
            ).fetchall()
        return {"agents": [public_agent(row) for row in rows], "limit": limit, "offset": offset}

    @app.post("/v1/agents/{agent_id}/heartbeat")
    def heartbeat(agent_id: str, data: HeartbeatRequest):
        now = int(time.time())
        if abs(now - data.timestamp) > CLOCK_SKEW_SECONDS:
            raise HTTPException(
                status_code=400,
                detail="heartbeat timestamp outside allowed clock skew",
            )

        with connect_db(db_path) as db:
            row = db.execute(
                "SELECT public_key FROM agents WHERE agent_id = ? AND status = 'active'",
                (agent_id,),
            ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="active agent not found")

        verify_heartbeat_signature(agent_id, data, row["public_key"])

        with connect_db(db_path) as db:
            db.execute("DELETE FROM used_nonces WHERE expires_at < ?", (now,))
            try:
                db.execute(
                    "INSERT INTO used_nonces(nonce, expires_at) VALUES (?, ?)",
                    (data.nonce, now + 600),
                )
            except sqlite3.IntegrityError as exc:
                raise HTTPException(
                    status_code=409, detail="heartbeat nonce already used"
                ) from exc

            updated = db.execute(
                "UPDATE agents SET last_seen_at = ? "
                "WHERE agent_id = ? AND status = 'active'",
                (now, agent_id),
            )
            if updated.rowcount != 1:
                raise HTTPException(status_code=404, detail="active agent not found")

        return {
            "agent_id": agent_id,
            "connection_state": "online",
            "last_seen_at": now,
            "presence_ttl_seconds": PRESENCE_TTL_SECONDS,
        }

    @app.get("/v1/agents/{agent_id}")
    def get_agent(agent_id: str):
        with connect_db(db_path) as db:
            row = db.execute(
                "SELECT * FROM agents WHERE agent_id = ? AND status = 'active'",
                (agent_id,),
            ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="active agent not found")
        return public_agent(row)

    @app.post("/v1/admin/registrations/{agent_id}/approve", dependencies=[Depends(require_admin)])
    def approve_agent(agent_id: str):
        now = int(time.time())
        with connect_db(db_path) as db:
            cur = db.execute(
                "UPDATE agents SET status = 'active', updated_at = ? WHERE agent_id = ? AND status = 'pending'",
                (now, agent_id),
            )
            if cur.rowcount != 1:
                raise HTTPException(status_code=404, detail="pending registration not found")
            db.execute(
                "INSERT INTO audit_events(agent_id, event_type, created_at) VALUES (?, 'approved', ?)",
                (agent_id, now),
            )
        return {"agent_id": agent_id, "status": "active"}

    @app.post("/v1/admin/agents/{agent_id}/revoke", dependencies=[Depends(require_admin)])
    def revoke_agent(agent_id: str):
        now = int(time.time())
        with connect_db(db_path) as db:
            cur = db.execute(
                "UPDATE agents SET status = 'revoked', updated_at = ? WHERE agent_id = ? AND status = 'active'",
                (now, agent_id),
            )
            if cur.rowcount != 1:
                raise HTTPException(status_code=404, detail="active agent not found")
            db.execute(
                "INSERT INTO audit_events(agent_id, event_type, created_at) VALUES (?, 'revoked', ?)",
                (agent_id, now),
            )
        return {"agent_id": agent_id, "status": "revoked"}

    return app


app = create_app()
