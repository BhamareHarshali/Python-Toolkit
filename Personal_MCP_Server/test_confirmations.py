import time

import confirmations
from confirmations import create_token, consume_token


def test_valid_token_works_once():
    token = create_token("delete_note", 1)
    assert consume_token(token, "delete_note", 1) is True
    assert consume_token(token, "delete_note", 1) is False  # already used


def test_token_for_a_different_note_is_rejected():
    token = create_token("delete_note", 1)
    assert consume_token(token, "delete_note", 2) is False


def test_expired_token_is_rejected(monkeypatch):
    token = create_token("delete_note", 1)
    future = time.time() + 10_000
    monkeypatch.setattr(confirmations.time, "time", lambda: future)
    assert consume_token(token, "delete_note", 1) is False