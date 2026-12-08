import secrets
import time

# Codes live in memory only and expire after 2 minutes
TOKEN_LIFETIME_SECONDS = 120
_pending = {}


def create_token(action, target_id):
    """Make a one-time code tied to one action on one item."""
    token = secrets.token_hex(16)
    _pending[token] = (action, target_id, time.time() + TOKEN_LIFETIME_SECONDS)
    return token


def consume_token(token, action, target_id):
    """Check a code. It works once, only for the same action and item,
    and only before it expires."""
    entry = _pending.pop(token, None)
    if entry is None:
        return False
    saved_action, saved_id, expires_at = entry
    return (
        saved_action == action
        and saved_id == target_id
        and time.time() <= expires_at
    )