import pytest

from rootcause.__main__ import main
from rootcause.ai_model import AIConfigError, from_environment


def test_missing_settings_are_named(monkeypatch):
    for name in ("AI_API_URL", "AI_API_KEY", "AI_MODEL"):
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(AIConfigError, match="AI_API_URL"):
        from_environment()


def test_cli_stops_cleanly_without_settings(monkeypatch, capsys):
    for name in ("AI_API_URL", "AI_API_KEY", "AI_MODEL"):
        monkeypatch.delenv(name, raising=False)
    assert main(["report", "data/sample_tickets.csv", "--ai"]) == 2
    assert "AI_MODEL" in capsys.readouterr().err
