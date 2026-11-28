import functools
import os


def get_mode():
    """Read the mode from the MCP_MODE environment variable.

    Anything other than 'read-write' is treated as 'read-only',
    so a typo can never accidentally grant write access.
    """
    mode = os.environ.get("MCP_MODE", "read-only").strip().lower()
    return "read-write" if mode == "read-write" else "read-only"


def requires_write(func):
    """Decorator: block this tool unless the server is in read-write mode."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        if get_mode() != "read-write":
            raise PermissionError(
                "This server is in read-only mode, so changes are not allowed. "
                "The owner must set MCP_MODE=read-write to enable them."
            )
        return func(*args, **kwargs)
    return wrapper