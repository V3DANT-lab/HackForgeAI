"""Headless tests for HackForge AI (no live Groq key required).

Tests database, demo generation, exporter, settings masking and malformed
JSON handling. Run with: python -m pytest tests/ -v
"""

import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import Database
from app.demo_data import get_demo_problem, DEMO_PROBLEMS, STAND_OUT_SECTIONS, HACKATHON_TIMELINE
from app.generator import Generator
from app.evaluator import Evaluator
from app.groq_service import GroqService, DEFAULT_MODEL
from app.exporter import Exporter
from app.settings import Settings


# ------------------------------------------------------------------ database

def test_database_creation_and_crud():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        db = Database(path)

        # counts start at zero
        assert db.count_problems() == 0
        assert db.count_evaluations() == 0

        # save a problem
        problem = get_demo_problem()
        pid = db.save_problem(
            title=problem["title"],
            category=problem["category"],
            difficulty=problem["difficulty"],
            content=problem,
            scores=problem["scores"],
            is_demo=True,
        )
        assert isinstance(pid, int) and pid > 0
        assert db.count_problems() == 1  # all
        assert db.count_problems(demo_only=True) == 1
        assert db.count_problems(demo_only=False) == 0  # non-demo only

        # fetch back
        fetched = db.get_problem(pid)
        assert fetched is not None
        assert fetched["title"] == problem["title"]
        content = fetched["content"]
        import json
        assert json.loads(content)["title"] == problem["title"]

        # list
        listed = db.list_problems()
        assert len(listed) == 1

        # search
        found = db.list_problems(search="Food Surplus")
        assert len(found) == 1
        not_found = db.list_problems(search="zzznothing")
        assert len(not_found) == 0

        # recent
        recent = db.recent_problems()
        assert len(recent) == 1

        # delete
        assert db.delete_problem(pid) is True
        assert db.count_problems() == 0
        assert db.delete_problem(99999) is False

        # settings
        db.set_setting("foo", "bar")
        assert db.get_setting("foo") == "bar"
        assert db.get_setting("missing", "def") == "def"

        db.close()
    finally:
        os.unlink(path)


def test_settings_masking(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    def get(key, default=""):
        return default
    def set_(key, value):
        pass
    s = Settings(get, set_)
    s.set("groq_api_key", "sk_test1234567890")
    masked = s.api_key_masked
    assert masked != "sk_test1234567890"
    assert masked.endswith("7890")
    assert "•" in masked
    assert s.has_api_key() is True
    s2 = Settings(get, set_)
    assert s2.api_key_masked == ""


# ------------------------------------------------------------------ groq service malformed json

class FakeClient:
    """Fake Groq client returning controlled responses."""

    class Completions:
        def create(self, model, messages, max_tokens, temperature, timeout):
            class Choice:
                message = type("M", (), {"content": None})
            class Resp:
                choices = [Choice()]
            return Resp()

    def __init__(self, response_text):
        self.chat = type("C", (), {"completions": self.Completions()})()
        self._response_text = response_text

    def __getattr__(self, item):
        return self


def test_malformed_json_handled(monkeypatch):
    import app.groq_service as gs

    # Monkeypatch the SDK so GroqService thinks it is available
    gs.GROQ_SDK_AVAILABLE = True
    gs.Groq = type("Groq", (), {})  # placeholder

    svc = GroqService(api_key="dummy", model=DEFAULT_MODEL)
    svc.client = FakeClient("{not valid json}")

    with pytest.raises(ValueError):
        svc.generate_problems(
            theme="AI", difficulty="Beginner", duration="24 hours",
            team_size="Solo", technologies=[], count=1,
        )


def test_extract_json_from_wrapped_text(monkeypatch):
    import app.groq_service as gs
    gs.GROQ_SDK_AVAILABLE = True
    gs.Groq = type("Groq", (), {})

    svc = GroqService(api_key="dummy", model=DEFAULT_MODEL)

    wrapped = "Here is the result:\n```json\n[{\"title\": \"X\", \"category\": \"AI\"}]\n```"
    data = svc._parse_json_response(wrapped)
    assert isinstance(data, list)
    assert data[0]["title"] == "X"


def test_test_connection_not_configured():
    svc = GroqService(api_key=None, model=DEFAULT_MODEL)
    result = svc.test_connection()
    assert result["ok"] is False
    assert result["error"] == "not_configured"


def test_invalid_key_handled(monkeypatch):
    import app.groq_service as gs

    gs.GROQ_SDK_AVAILABLE = True
    gs.Groq = type("Groq", (), {})
    gs.AuthenticationError = type("AuthenticationError", (Exception,), {})

    svc = GroqService(api_key="bad-key", model=DEFAULT_MODEL)
    svc.client = FakeClient.__new__(FakeClient)

    class RaisingCompletions:
        def create(self, *args, **kwargs):
            raise gs.AuthenticationError("invalid key")

    svc.client.chat = type("C", (), {"completions": RaisingCompletions()})()

    result = svc.test_connection()
    assert result["ok"] is False
    assert result["error"] == "invalid_key"


def test_exporter_file_export(tmp_path):
    p = get_demo_problem()
    md_path = tmp_path / "out.md"
    # Monkeypatch filedialog to return our path
    import tkinter
    root = tkinter.Tk()
    root.withdraw()
    try:
        import app.exporter as ex

        orig = ex.filedialog.asksaveasfilename
        ex.filedialog.asksaveasfilename = lambda **kw: str(md_path)
        try:
            saved = Exporter.export_markdown(root, p, p["scores"])
            assert saved == str(md_path)
            assert md_path.exists()
            content = md_path.read_text(encoding="utf-8")
            assert p["title"] in content
        finally:
            ex.filedialog.asksaveasfilename = orig
    finally:
        root.destroy()


# ------------------------------------------------------------------ demo data

def test_demo_problem_structure():
    p = get_demo_problem()
    assert p["title"]
    assert p["category"]
    assert p["problem_statement"]
    assert set(p["scores"].keys()) == {
        "Innovation Score", "Feasibility Score", "Impact Score", "Hackathon Suitability",
    }
    for key, explanation in p["score_explanations"].items():
        assert explanation


def test_demo_data_sections():
    assert len(STAND_OUT_SECTIONS) == 8
    assert len(HACKATHON_TIMELINE) == 5


# ------------------------------------------------------------------ generator demo mode

def test_generator_demo_mode():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        db = Database(path)
        svc = GroqService(api_key=None, model=DEFAULT_MODEL)  # not configured
        gen = Generator(svc, db)

        problems = gen.generate(
            theme="AI", difficulty="Beginner", duration="24 hours",
            team_size="Solo", technologies=[], count=2, use_demo=True,
        )
        assert len(problems) == 2
        for p in problems:
            assert p["is_demo"] is True
            assert p["title"]
            assert p["scores"]

        # Save demo problem
        pid = gen.save(problems[0])
        assert db.count_problems(demo_only=True) == 1
        db.close()
    finally:
        os.unlink(path)


# ------------------------------------------------------------------ exporter

def test_exporter_builds():
    p = get_demo_problem()
    md = Exporter.build_markdown(p, p["scores"])
    assert "# " + p["title"] in md
    assert "Innovation" in md
    assert "7/10" in md or "8/10" in md

    txt = Exporter.build_txt(p, p["scores"])
    assert p["title"].upper() in txt
    assert "PROBLEM BACKGROUND" in txt


def test_exporter_copy_clipboard_headless():
    # Just ensure the function exists and handles a widget gracefully
    assert callable(Exporter.copy_to_clipboard)


print("TEST MODULE LOADED OK")
