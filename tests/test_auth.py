"""Automated tests for AGROSMART authentication (SQLite + PBKDF2 hashing)."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from backend.auth import (
    DEMO_PASSWORD,
    DEMO_USERNAME,
    authenticate_user,
    hash_password,
    init_db,
    register_user,
    verify_password,
)


def test_password_hashing_and_verification() -> None:
    digest = hash_password("Secret@123")
    assert "$" in digest
    assert "Secret@123" not in digest
    assert verify_password("Secret@123", digest) is True
    assert verify_password("wrong-password", digest) is False
    assert verify_password("Secret@123", "malformed-hash") is False


def test_demo_user_seeded_and_authenticated(tmp_path: Path) -> None:
    db = tmp_path / "users.db"
    init_db(db)

    user = authenticate_user(DEMO_USERNAME, DEMO_PASSWORD, db_path=db)
    assert user is not None
    assert user["username"] == DEMO_USERNAME
    assert "password_hash" not in user

    # Case-insensitive username and whitespace trimming
    user_upper = authenticate_user(f"  {DEMO_USERNAME.upper()}  ", DEMO_PASSWORD, db_path=db)
    assert user_upper is not None
    assert user_upper["username"] == DEMO_USERNAME

    assert authenticate_user(DEMO_USERNAME, "incorrect", db_path=db) is None


def test_register_and_validation_rules(tmp_path: Path) -> None:
    db = tmp_path / "users.db"
    init_db(db, seed_demo=False)

    ok, msg = register_user("ab", "Short User", "password123", db_path=db)
    assert ok is False and msg == "auth_err_username"

    ok, msg = register_user("ramesh", "R", "password123", db_path=db)
    assert ok is False and msg == "auth_err_fullname"

    ok, msg = register_user("ramesh", "Ramesh Kumar", "123", db_path=db)
    assert ok is False and msg == "auth_err_password_short"

    ok, msg = register_user("Ramesh", "Ramesh Kumar", "strongpass", db_path=db)
    assert ok is True and msg == "auth_msg_registered"

    # Duplicate username rejected (case-insensitive)
    ok, msg = register_user("ramesh", "Another Ramesh", "strongpass", db_path=db)
    assert ok is False and msg == "auth_err_exists"

    # Verify password is stored hashed in SQLite, never plaintext
    with sqlite3.connect(str(db)) as conn:
        stored_hash = conn.execute(
            "SELECT password_hash FROM users WHERE username = ?", ("ramesh",)
        ).fetchone()[0]
    assert stored_hash != "strongpass"
    assert verify_password("strongpass", stored_hash) is True

    authed = authenticate_user("ramesh", "strongpass", db_path=db)
    assert authed is not None
    assert authed["full_name"] == "Ramesh Kumar"
