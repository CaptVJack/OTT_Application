"""Authentication utility helpers.

Provides:
- Password hashing/verification (PBKDF2)
- Signed bearer token generation/verification
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time
from typing import Any, Dict, Optional


TOKEN_SECRET = os.getenv("AUTH_TOKEN_SECRET", "cinemamatch-dev-secret-change-me")
TOKEN_TTL_SECONDS = int(os.getenv("AUTH_TOKEN_TTL_SECONDS", "604800"))  # 7 days


def _b64_url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("utf-8").rstrip("=")


def _b64_url_decode(raw: str) -> bytes:
    padded = raw + "=" * (-len(raw) % 4)
    return base64.urlsafe_b64decode(padded.encode("utf-8"))


def hash_password(password: str) -> str:
    """Return PBKDF2-SHA256 hash in format: pbkdf2_sha256$iterations$salt$hash."""
    iterations = 200_000
    salt = base64.urlsafe_b64encode(os.urandom(16)).decode("utf-8").rstrip("=")
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        iterations,
    )
    digest_str = _b64_url_encode(digest)
    return f"pbkdf2_sha256${iterations}${salt}${digest_str}"


def verify_password(password: str, encoded_hash: str) -> bool:
    """Verify a plaintext password against PBKDF2 hash."""
    try:
        algorithm, iterations_str, salt, digest_str = encoded_hash.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        iterations = int(iterations_str)
    except ValueError:
        return False

    computed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        iterations,
    )
    return hmac.compare_digest(_b64_url_encode(computed), digest_str)


def create_access_token(subject: str, extra_claims: Optional[Dict[str, Any]] = None) -> str:
    """Create signed compact token with expiry and arbitrary claims."""
    claims: Dict[str, Any] = {
        "sub": subject,
        "iat": int(time.time()),
        "exp": int(time.time()) + TOKEN_TTL_SECONDS,
    }
    if extra_claims:
        claims.update(extra_claims)

    payload = _b64_url_encode(json.dumps(claims, separators=(",", ":")).encode("utf-8"))
    signature = hmac.new(TOKEN_SECRET.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).digest()
    return f"{payload}.{_b64_url_encode(signature)}"


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """Return token claims if valid and unexpired; otherwise None."""
    try:
        payload_part, signature_part = token.split(".", 1)
    except ValueError:
        return None

    expected_sig = hmac.new(
        TOKEN_SECRET.encode("utf-8"),
        payload_part.encode("utf-8"),
        hashlib.sha256,
    ).digest()
    if not hmac.compare_digest(_b64_url_encode(expected_sig), signature_part):
        return None

    try:
        claims = json.loads(_b64_url_decode(payload_part).decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None

    if int(claims.get("exp", 0)) < int(time.time()):
        return None

    return claims
