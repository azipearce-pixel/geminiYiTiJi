from __future__ import annotations

import json

import pytest


def test_render_cookie_secret_file_imports_into_upstream_account_store(tmp_path, monkeypatch):
    from aistudio_api.api.render_secrets import import_render_cookie
    from aistudio_api.infrastructure.account.account_store import AccountStore
    from aistudio_api.infrastructure.account.credential_cache import (
        load_cookies_from_auth_file,
    )

    cookie_file = tmp_path / "cookie1.json"
    cookie_file.write_text(
        json.dumps(
            [
                {"name": "SAPISID", "value": "test-sapisid", "domain": ".google.com"},
                {"name": "SID", "value": "test-sid", "domain": ".google.com"},
            ]
        ),
        encoding="utf-8",
    )

    for name in (
        "AISTUDIO_COOKIE",
        "AISTUDIO_COOKIE_FILE",
        "AISTUDIO_COOKIE1",
        "AISTUDIO_COOKIE_1",
        "AISTUDIO_COOKIE2_FILE",
        "AISTUDIO_COOKIE3_FILE",
        "GOOGLE_API_KEYS",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("AISTUDIO_COOKIE1_FILE", str(cookie_file))
    monkeypatch.setenv("AISTUDIO_COOKIE_TIER", "Free")

    store = AccountStore(accounts_dir=tmp_path / "accounts")
    import_render_cookie(store)

    accounts = store.list_accounts()
    assert len(accounts) == 1
    assert accounts[0].id == "render_env_cookie_1"
    auth_path = store.get_auth_path(accounts[0].id)
    assert auth_path is not None
    assert load_cookies_from_auth_file(auth_path) == {
        "SAPISID": "test-sapisid",
        "SID": "test-sid",
    }


@pytest.mark.asyncio
async def test_google_api_key_pool_round_robins_each_attempt(monkeypatch):
    from aistudio_api.api.routes_openai import GoogleApiKeyPool

    for name in (
        "GOOGLE_API_KEYS",
        "GOOGLE_AI_STUDIO_API_KEYS",
        "GEMINI_API_KEYS",
        "GOOGLE_API_KEY",
        "GEMINI_API_KEY",
        "GOOGLE_API_KEYS_FILE",
        "GEMINI_API_KEYS_FILE",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("GOOGLE_API_KEYS", "key-one,key-two")

    pool = GoogleApiKeyPool()
    assert await pool.next_key() == "key-one"
    assert await pool.next_key() == "key-two"
    assert await pool.next_key() == "key-one"

    # A request-level retry skips a key already attempted by that request.
    attempted = {"key-two"}
    assert await pool.next_key(attempted) == "key-one"


def test_render_cookie_import_honors_legacy_name_and_first_duplicate(tmp_path, monkeypatch):
    from aistudio_api.api.render_secrets import import_render_cookie
    from aistudio_api.infrastructure.account.account_store import AccountStore

    monkeypatch.setenv(
        "AISTUDIO_COOKIE",
        '[{"name":"SAPISID","value":"first"},{"name":"SAPISID","value":"second"}]',
    )
    monkeypatch.delenv("AISTUDIO_COOKIE_FILE", raising=False)
    monkeypatch.setenv("AISTUDIO_COOKIE_NAME", "My Render Cookie")
    for name in (
        *(f"AISTUDIO_COOKIE{i}_FILE" for i in range(1, 11)),
        *(f"AISTUDIO_COOKIE_{i}_FILE" for i in range(1, 11)),
        *(f"AISTUDIO_COOKIE{i}" for i in range(1, 11)),
        *(f"AISTUDIO_COOKIE_{i}" for i in range(1, 11)),
    ):
        monkeypatch.delenv(name, raising=False)

    store = AccountStore(accounts_dir=tmp_path / "accounts")
    import_render_cookie(store)

    accounts = store.list_accounts()
    assert len(accounts) == 1
    assert accounts[0].name == "My Render Cookie"
    auth_path = store.get_auth_path(accounts[0].id)
    assert auth_path is not None
    from aistudio_api.infrastructure.account.credential_cache import load_cookies_from_auth_file

    assert load_cookies_from_auth_file(auth_path)["SAPISID"] == "first"
