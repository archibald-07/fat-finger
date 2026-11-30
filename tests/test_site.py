from pathlib import Path


def test_site_links_repo_tag():
    text = Path("site/index.html").read_text(encoding="utf-8")
    assert "github.com/archibald-07/fat-finger/tree/v1.0.0" in text


def test_site_warns_testnet_only():
    text = Path("site/index.html").read_text(encoding="utf-8")
    assert "réduit le risque, ne garantit rien" in text
    assert "testnet" in text.lower()


def test_site_shows_install_command():
    text = Path("site/index.html").read_text(encoding="utf-8")
    assert "pip install git+https://github.com/archibald-07/fat-finger.git@v1.0.0" in text
