"""
Startup defaults. QUERY_MODE: templates is the default; legacy runs only when set on purpose, and prints a warning
at startup. LLM_PROVIDER: gemini is the default.

Each case imports app_optimized in a separate process with a controlled environment: .env is not read (so a
QUERY_MODE line there can't interfere), the AI keys are blank (no AI calls) and the database is not contacted.
"""
import os
import subprocess
import sys

from conftest import BACKEND_DIR

PROBE = """
import asyncio, dotenv
dotenv.load_dotenv = lambda *a, **k: False          # ignore src/backend/.env
import app_optimized as app
app.db_manager.test_connection = lambda: False       # no database needed
app.db_manager.check_reader_login = lambda: None
print("MODE=" + app.QUERY_MODE)
print("PROVIDER=" + app.LLM_PROVIDER + " MODEL=" + app.ACTIVE_MODEL + " GEMINI_MODEL=" + app.GEMINI_MODEL)
asyncio.run(app.startup_event())
"""


def run_probe(query_mode=None, llm_provider=None):
    env = {k: v for k, v in os.environ.items() if k not in ("QUERY_MODE", "LLM_PROVIDER")}
    env.update(GEMINI_API_KEY="", CLAUDE_API_KEY="", PYTHONUTF8="1")
    if query_mode is not None:
        env["QUERY_MODE"] = query_mode
    if llm_provider is not None:
        env["LLM_PROVIDER"] = llm_provider
    return subprocess.run([sys.executable, "-c", PROBE], cwd=BACKEND_DIR, env=env, capture_output=True,
                          text=True, timeout=120)


def test_default_is_templates_without_warning():
    proc = run_probe()
    assert proc.returncode == 0, proc.stderr[-1500:]
    assert "MODE=templates" in proc.stdout
    assert "Query mode: templates" in proc.stdout
    assert "WARNING: QUERY_MODE=legacy" not in proc.stdout


def test_empty_value_is_templates():
    proc = run_probe("")
    assert proc.returncode == 0, proc.stderr[-1500:]
    assert "MODE=templates" in proc.stdout


def test_legacy_only_when_set_and_warns():
    proc = run_probe("legacy")
    assert proc.returncode == 0, proc.stderr[-1500:]
    assert "MODE=legacy" in proc.stdout
    assert "WARNING: QUERY_MODE=legacy" in proc.stdout


def test_unknown_mode_is_rejected():
    proc = run_probe("legasy")
    assert proc.returncode != 0
    assert "QUERY_MODE must be" in proc.stderr


def test_default_llm_provider_is_gemini():
    proc = run_probe()
    assert proc.returncode == 0, proc.stderr[-1500:]
    line = next(l for l in proc.stdout.splitlines() if l.startswith("PROVIDER="))
    fields = dict(f.split("=", 1) for f in line.split())
    assert fields["PROVIDER"] == "gemini" and fields["MODEL"] == fields["GEMINI_MODEL"]


def test_claude_only_when_set():
    proc = run_probe(llm_provider="claude")
    assert proc.returncode == 0, proc.stderr[-1500:]
    assert "PROVIDER=claude " in proc.stdout
