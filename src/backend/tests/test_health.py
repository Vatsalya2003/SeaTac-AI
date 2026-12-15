"""
/api/health is "healthy" only when an AI key is set and the database is online. Otherwise it is "degraded",
and llm_status says "not configured" when no AI key is set.

No AI API is called (the keys are blanked before app_optimized is imported) and the database check is
replaced by a stub, so these tests don't need MySQL.
"""
import asyncio
import importlib
import os
import sys

import pytest

from conftest import BACKEND_DIR


@pytest.fixture(scope="module")
def app():
    old = os.environ.get("QUERY_MODE")
    os.environ["QUERY_MODE"] = "templates"
    os.environ["GEMINI_API_KEY"] = ""   # no AI client is created
    os.environ["CLAUDE_API_KEY"] = ""
    if str(BACKEND_DIR) not in sys.path:
        sys.path.insert(0, str(BACKEND_DIR))
    module = sys.modules.get("app_optimized")
    module = importlib.reload(module) if module else importlib.import_module("app_optimized")
    yield module
    if old is None:
        os.environ.pop("QUERY_MODE", None)
    else:
        os.environ["QUERY_MODE"] = old


def health(app, monkeypatch, database_online, llm_client="unchanged"):
    monkeypatch.setattr(app.db_manager, "test_connection", lambda: database_online)
    if llm_client != "unchanged":
        monkeypatch.setattr(app, "claude_client", llm_client)
    return asyncio.run(app.health_check())


def test_blank_api_key_reports_degraded_and_not_configured(app, monkeypatch):
    assert app.claude_client is None, "a blank key must not create an AI client"
    r = health(app, monkeypatch, database_online=True)
    assert r.status == "degraded"
    assert r.llm_status == "not configured" and r.llm_provider == app.LLM_PROVIDER
    assert r.claude_enabled is False and r.database_status == "online"


def test_key_set_and_database_online_reports_healthy(app, monkeypatch):
    r = health(app, monkeypatch, database_online=True, llm_client=object())
    assert r.status == "healthy" and r.llm_status == "configured" and r.claude_enabled is True


def test_database_offline_reports_degraded(app, monkeypatch):
    r = health(app, monkeypatch, database_online=False, llm_client=object())
    assert r.status == "degraded" and r.database_status == "offline" and r.llm_status == "configured"


def test_no_key_and_database_offline_reports_degraded(app, monkeypatch):
    r = health(app, monkeypatch, database_online=False, llm_client=None)
    assert r.status == "degraded" and r.llm_status == "not configured" and r.database_status == "offline"


def test_health_route_returns_the_ai_provider_fields(app):
    route = next(r for r in app.app.routes if getattr(r, "path", None) == "/api/health")
    assert route.response_model is app.HealthResponse
    assert {"status", "llm_provider", "llm_status", "claude_enabled", "database_status"} <= set(
        app.HealthResponse.model_fields)
