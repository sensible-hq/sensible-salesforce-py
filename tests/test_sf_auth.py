import pytest


def test_get_sf_client_missing_env_raises(monkeypatch):
    monkeypatch.delenv("SF_USERNAME", raising=False)
    monkeypatch.delenv("SF_PASSWORD", raising=False)
    monkeypatch.delenv("SF_SECURITY_TOKEN", raising=False)
    from sf_auth import get_sf_client
    with pytest.raises(KeyError):
        get_sf_client()
