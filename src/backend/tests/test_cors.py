"""
CORS: only origins listed in ALLOWED_ORIGINS (default http://localhost:3000) may call the API from a browser,
and credentials are not allowed. Uses the root route "/", which needs no database or AI.
"""
import asyncio
import importlib
import os
import sys

import httpx
import pytest

ALLOWED = "http://localhost:3000"
PREFLIGHT = {"Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "content-type"}


def load_app(allowed_origins):
    """Import app_optimized with ALLOWED_ORIGINS set (None = unset), in templates mode, without AI keys."""
    saved = {k: os.environ.get(k) for k in ("ALLOWED_ORIGINS", "QUERY_MODE", "GEMINI_API_KEY", "CLAUDE_API_KEY")}
    os.environ.update(QUERY_MODE="templates", GEMINI_API_KEY="", CLAUDE_API_KEY="")
    if allowed_origins is None:
        os.environ.pop("ALLOWED_ORIGINS", None)
    else:
        os.environ["ALLOWED_ORIGINS"] = allowed_origins
    try:
        module = sys.modules.get("app_optimized")
        return importlib.reload(module) if module else importlib.import_module("app_optimized")
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class Client:
    """Sends requests straight to the ASGI app (no server, no startup event). Starlette's TestClient
    doesn't work with the pinned fastapi 0.109 and httpx 0.28."""
    def __init__(self, app):
        self.app = app

    def request(self, method, path, headers):
        async def send():
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=self.app),
                                         base_url="http://testserver") as c:
                return await c.request(method, path, headers=headers)
        return asyncio.run(send())

    def options(self, path, headers):
        return self.request("OPTIONS", path, headers)

    def get(self, path, headers):
        return self.request("GET", path, headers)


@pytest.fixture(scope="module")
def client():
    app = load_app(None)
    assert app.ALLOWED_ORIGINS == [ALLOWED]
    return Client(app.app)


def test_default_allowlist_is_the_dev_frontend():
    assert load_app(None).ALLOWED_ORIGINS == [ALLOWED]


def test_allowlist_is_read_from_the_environment():
    app = load_app(" http://localhost:3000/ , https://seatac.example.org ")
    assert app.ALLOWED_ORIGINS == [ALLOWED, "https://seatac.example.org"]


def test_listed_origin_is_allowed(client):
    r = client.options("/api/query", headers={"Origin": ALLOWED, **PREFLIGHT})
    assert r.status_code == 200
    assert r.headers.get("access-control-allow-origin") == ALLOWED
    assert "access-control-allow-credentials" not in r.headers
    r = client.get("/", headers={"Origin": ALLOWED})
    assert r.headers.get("access-control-allow-origin") == ALLOWED


def test_unlisted_origin_is_rejected(client):
    evil = "http://evil.example.com"
    r = client.options("/api/query", headers={"Origin": evil, **PREFLIGHT})
    assert r.status_code == 400  # the browser blocks the real request
    assert "access-control-allow-origin" not in r.headers
    r = client.get("/", headers={"Origin": evil})
    assert "access-control-allow-origin" not in r.headers  # the browser hides the response from the page


def test_same_machine_other_port_is_rejected(client):
    r = client.options("/api/query", headers={"Origin": "http://localhost:5173", **PREFLIGHT})
    assert r.status_code == 400
