import os
import sqlite3
from pathlib import Path

# Use MCP_DB_PATH if set (Docker uses this); otherwise store the database
# next to this script, exactly as before
DB_PATH = Path(
    os.environ.get("MCP_DB_PATH") or Path(__file__).parent / "personal_data.db"
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS notes (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT NOT NULL,
    content    TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS expenses (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    amount      REAL NOT NULL CHECK (amount > 0),
    category    TEXT NOT NULL,
    description TEXT,
    spent_on    TEXT NOT NULL DEFAULT (date('now')),
    created_at  TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS tasks (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    title        TEXT NOT NULL,
    status       TEXT NOT NULL DEFAULT 'pending'
                 CHECK (status IN ('pending', 'done')),
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at TEXT
);
"""


def get_connection(db_path=None):
    """Open a connection to the database."""
    conn = sqlite3.connect(db_path or DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path=None):
    """Create the tables if they don't exist yet."""
    conn = get_connection(db_path)
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()


# ==========================================
# HELPER FUNCTION
# ==========================================

def _rows_to_dicts(rows):
    """Turn database rows into plain dictionaries."""
    return [dict(row) for row in rows]


# ==========================================
# NOTES FUNCTIONS
# ==========================================

def add_note(title, content, db_path=None):
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            "INSERT INTO notes (title, content) VALUES (?, ?)",
            (title, content),
        )
        conn.commit()
        return {"id": cur.lastrowid, "title": title, "content": content}
    finally:
        conn.close()


def list_notes(db_path=None):
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT * FROM notes ORDER BY id DESC"
        ).fetchall()
        return _rows_to_dicts(rows)
    finally:
        conn.close()


def search_notes(keyword, db_path=None):
    conn = get_connection(db_path)
    try:
        pattern = f"%{keyword}%"
        rows = conn.execute(
            "SELECT * FROM notes WHERE title LIKE ? OR content LIKE ? "
            "ORDER BY id DESC",
            (pattern, pattern),
        ).fetchall()
        return _rows_to_dicts(rows)
    finally:
        conn.close()


# ==========================================
# EXPENSE FUNCTIONS
# ==========================================

def add_expense(amount, category, description=None, spent_on=None,
                db_path=None):
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            "INSERT INTO expenses (amount, category, description, spent_on) "
            "VALUES (?, ?, ?, COALESCE(?, date('now')))",
            (amount, category, description, spent_on),
        )
        conn.commit()
        return {"id": cur.lastrowid, "amount": amount, "category": category}
    finally:
        conn.close()


def list_expenses(category=None, db_path=None):
    conn = get_connection(db_path)
    try:
        if category:
            rows = conn.execute(
                "SELECT * FROM expenses WHERE category = ? ORDER BY id DESC",
                (category,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM expenses ORDER BY id DESC"
            ).fetchall()
        return _rows_to_dicts(rows)
    finally:
        conn.close()


def total_expenses(category=None, db_path=None):
    conn = get_connection(db_path)
    try:
        if category:
            row = conn.execute(
                "SELECT COALESCE(SUM(amount), 0) AS total FROM expenses "
                "WHERE category = ?",
                (category,),
            ).fetchone()
        else:
            row = conn.execute(
                "SELECT COALESCE(SUM(amount), 0) AS total FROM expenses"
            ).fetchone()
        return row["total"]
    finally:
        conn.close()


# ==========================================
# TASK FUNCTIONS
# ==========================================

def add_task(title, db_path=None):
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            "INSERT INTO tasks (title) VALUES (?)", (title,)
        )
        conn.commit()
        return {"id": cur.lastrowid, "title": title, "status": "pending"}
    finally:
        conn.close()


def list_tasks(status=None, db_path=None):
    conn = get_connection(db_path)
    try:
        if status:
            rows = conn.execute(
                "SELECT * FROM tasks WHERE status = ? ORDER BY id DESC",
                (status,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM tasks ORDER BY id DESC"
            ).fetchall()
        return _rows_to_dicts(rows)
    finally:
        conn.close()


def complete_task(task_id, db_path=None):
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            "UPDATE tasks SET status = 'done', completed_at = CURRENT_TIMESTAMP "
            "WHERE id = ?",
            (task_id,),
        )
        conn.commit()
        if cur.rowcount == 0:
            raise ValueError(f"No task found with id {task_id}")
        return {"id": task_id, "status": "done"}
    finally:
        conn.close()


# ---------- DELETE ----------

def get_note(note_id, db_path=None):
    conn = get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT * FROM notes WHERE id = ?", (note_id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def delete_note(note_id, db_path=None):
    conn = get_connection(db_path)
    try:
        cur = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        conn.commit()
        if cur.rowcount == 0:
            raise ValueError(f"No note found with id {note_id}")
        return {"id": note_id, "deleted": True}
    finally:
        conn.close()