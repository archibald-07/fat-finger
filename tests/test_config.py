import pytest

from fatfinger.config import load_config, profile_defaults


def test_invalid_threshold_rejected(tmp_path):
    cfg = tmp_path / "bad.toml"
    cfg.write_text(
        '[global]\nmode="actif"\n[rules.max_order_size]\nactive=true\nmax_btc=-1\n',
        encoding="utf-8",
    )
    with pytest.raises(ValueError):
        load_config(str(cfg))


def test_profile_defaults_are_used():
    assert profile_defaults("swing")["max_order_size"]["max_btc"] > 0
