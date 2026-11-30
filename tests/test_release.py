from pathlib import Path


def test_ci_runs_pytest():
    text = Path(".github/workflows/tests.yml").read_text(encoding="utf-8")
    assert "python -m pytest -v" in text
    assert "on:" in text and "push:" in text
