"""SQLite-backed authentication helper for AGROSMART.

Uses standard-library PBKDF2-HMAC-SHA256 with per-user random salts so no
extra third-party dependencies are required.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
import sqlite3
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "users.db"

DEMO_USERNAME = "farmer"
DEMO_FULL_NAME = "Demo Farmer"
DEMO_PASSWORD = "agrosmart123"
DEMO_ROLE = "farmer"

_PBKDF2_ITERATIONS = 100_000


def _connect(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str, salt: bytes | None = None) -> str:
    """Return a salted PBKDF2-HMAC-SHA256 digest encoded as 'salt_hex$hash_hex'."""
    if salt is None:
        salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        _PBKDF2_ITERATIONS,
    )
    return f"{salt.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plaintext password against a stored 'salt_hex$hash_hex' string."""
    try:
        salt_hex, expected_hex = stored_hash.split("$", 1)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(expected_hex)
    except ValueError:
        return False
    candidate = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        _PBKDF2_ITERATIONS,
    )
    return hmac.compare_digest(candidate, expected)


def init_db(db_path: Path = DEFAULT_DB_PATH, seed_demo: bool = True) -> None:
    """Create the users table if missing and optionally seed a demo account."""
    with _connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'farmer',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        if seed_demo:
            existing = conn.execute(
                "SELECT id FROM users WHERE username = ?",
                (DEMO_USERNAME,),
            ).fetchone()
            if existing is None:
                conn.execute(
                    """
                    INSERT INTO users (username, full_name, password_hash, role)
                    VALUES (?, ?, ?, ?)
                    """,
                    (DEMO_USERNAME, DEMO_FULL_NAME, hash_password(DEMO_PASSWORD), DEMO_ROLE),
                )
        conn.commit()


def register_user(
    username: str,
    full_name: str,
    password: str,
    role: str = "farmer",
    db_path: Path = DEFAULT_DB_PATH,
) -> tuple[bool, str]:
    """Register a new user. Returns (success, message_key_or_text)."""
    clean_username = username.strip().lower()
    clean_name = full_name.strip()

    if len(clean_username) < 3 or " " in clean_username:
        return False, "auth_err_username"
    if len(clean_name) < 2:
        return False, "auth_err_fullname"
    if len(password) < 6:
        return False, "auth_err_password_short"

    init_db(db_path, seed_demo=False)
    try:
        with _connect(db_path) as conn:
            conn.execute(
                """
                INSERT INTO users (username, full_name, password_hash, role)
                VALUES (?, ?, ?, ?)
                """,
                (clean_username, clean_name, hash_password(password), role),
            )
            conn.commit()
    except sqlite3.IntegrityError:
        return False, "auth_err_exists"

    return True, "auth_msg_registered"


def authenticate_user(
    username: str,
    password: str,
    db_path: Path = DEFAULT_DB_PATH,
) -> dict[str, Any] | None:
    """Validate credentials and return a safe user dict (without password hash)."""
    clean_username = username.strip().lower()
    if not clean_username or not password:
        return None

    init_db(db_path, seed_demo=True)
    with _connect(db_path) as conn:
        row = conn.execute(
            "SELECT id, username, full_name, password_hash, role, created_at FROM users WHERE username = ?",
            (clean_username,),
        ).fetchone()

    if row is None or not verify_password(password, row["password_hash"]):
        return None

    return {
        "id": row["id"],
        "username": row["username"],
        "full_name": row["full_name"],
        "role": row["role"],
        "created_at": row["created_at"],
    }
