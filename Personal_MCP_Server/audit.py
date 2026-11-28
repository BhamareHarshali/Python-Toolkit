import functools
import json

from database import get_connection

AUDIT_SCHEMA = """
CREATE TABLE IF NOT EXISTS audit_log (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    tool      TEXT NOT NULL,
    arguments TEXT,
    status    TEXT NOT NULL,
    error     TEXT
);
"""


def init_audit(db_path=None):
    """Create the audit_log table if it doesn't exist."""
    conn = get_connection(db_path)
    try:
        conn.executescript(AUDIT_SCHEMA)
        conn.commit()
    finally:
        conn.close()


def log_call(tool, arguments, status, error=None, db_path=None):
    """Write one row to the audit log."""
    try:
        conn = get_connection(db_path)
        try:
            conn.execute(
                "INSERT INTO audit_log (tool, arguments, status, error) "
                "VALUES (?, ?, ?, ?)",
                (tool, json.dumps(arguments, default=str), status, error),
            )
            conn.commit()
        finally:
            conn.close()
    except Exception:
        # A logging problem must never crash the tool itself.
        # (No print() here: it would corrupt the STDIO connection.)
        pass


def audited(func):
    """Decorator: record every call to the wrapped tool."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            result = func(*args, **kwargs)
        except PermissionError as exc:
            log_call(func.__name__, kwargs, "denied", str(exc))
            raise
        except Exception as exc:
            log_call(func.__name__, kwargs, "error", str(exc))
            raise
        log_call(func.__name__, kwargs, "success")
        return result
    return wrapper