from pathlib import Path


def test_readme_install_command():
    text = Path("README.md").read_text(encoding="utf-8")
    assert "pip install git+https://github.com/archibald-07/fat-finger.git@v1.0.0" in text


def test_readme_has_ci_badge():
    text = Path("README.md").read_text(encoding="utf-8")
    assert "actions/workflows/tests.yml/badge.svg" in text
