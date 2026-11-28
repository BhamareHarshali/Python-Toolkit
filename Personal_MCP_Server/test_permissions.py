import pytest

from permissions import get_mode, requires_write


@requires_write
def dummy_write():
    return "changed"


def test_default_mode_is_read_only(monkeypatch):
    monkeypatch.delenv("MCP_MODE", raising=False)
    assert get_mode() == "read-only"


def test_typo_falls_back_to_read_only(monkeypatch):
    monkeypatch.setenv("MCP_MODE", "read_write")  # typo: underscore
    assert get_mode() == "read-only"


def test_write_blocked_in_read_only(monkeypatch):
    monkeypatch.setenv("MCP_MODE", "read-only")
    with pytest.raises(PermissionError):
        dummy_write()


def test_write_allowed_in_read_write(monkeypatch):
    monkeypatch.setenv("MCP_MODE", "read-write")
    assert dummy_write() == "changed"