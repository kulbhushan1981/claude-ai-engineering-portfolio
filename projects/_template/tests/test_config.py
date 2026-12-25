import pytest

from project_name import ConfigError, get_api_key


def test_missing_key_raises(monkeypatch):
    # Intent: a missing key must fail fast with a clear, typed error.
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(ConfigError):
        get_api_key()


def test_blank_key_raises(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "   ")
    with pytest.raises(ConfigError):
        get_api_key()


def test_valid_key_returned(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    assert get_api_key() == "test-key"
