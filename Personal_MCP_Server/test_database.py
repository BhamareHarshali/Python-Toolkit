import sqlite3

import pytest

import database as db


@pytest.fixture
def db_path(tmp_path):
    """Give every test its own empty, temporary database."""
    path = tmp_path / "test.db"
    db.init_db(path)
    return path


# ---------- NOTES ----------

def test_add_and_list_notes(db_path):
    db.add_note("Shopping", "Buy milk", db_path)
    notes = db.list_notes(db_path)
    assert len(notes) == 1
    assert notes[0]["title"] == "Shopping"


def test_search_notes_finds_match_only(db_path):
    db.add_note("Shopping", "Buy milk", db_path)
    db.add_note("Work", "Finish report", db_path)
    results = db.search_notes("milk", db_path)
    assert len(results) == 1
    assert results[0]["title"] == "Shopping"


def test_search_is_safe_from_sql_injection(db_path):
    db.add_note("Keep me", "Important", db_path)
    db.search_notes("'; DROP TABLE notes; --", db_path)
    # The table must still exist and still hold our note
    assert len(db.list_notes(db_path)) == 1


# ---------- EXPENSES ----------

def test_add_expense_and_total(db_path):
    db.add_expense(450, "groceries", None, None, db_path)
    db.add_expense(50, "transport", None, None, db_path)
    assert db.total_expenses(None, db_path) == 500


def test_total_by_category(db_path):
    db.add_expense(450, "groceries", None, None, db_path)
    db.add_expense(50, "transport", None, None, db_path)
    assert db.total_expenses("groceries", db_path) == 450


def test_total_is_zero_when_empty(db_path):
    assert db.total_expenses(None, db_path) == 0


def test_negative_expense_is_rejected(db_path):
    with pytest.raises(sqlite3.IntegrityError):
        db.add_expense(-10, "groceries", None, None, db_path)


def test_zero_expense_is_rejected(db_path):
    with pytest.raises(sqlite3.IntegrityError):
        db.add_expense(0, "groceries", None, None, db_path)


# ---------- TASKS ----------

def test_new_task_is_pending(db_path):
    task = db.add_task("Write tests", db_path)
    assert task["status"] == "pending"


def test_complete_task(db_path):
    task = db.add_task("Write tests", db_path)
    db.complete_task(task["id"], db_path)
    done = db.list_tasks("done", db_path)
    assert len(done) == 1
    assert done[0]["completed_at"] is not None


def test_complete_missing_task_raises_error(db_path):
    with pytest.raises(ValueError):
        db.complete_task(999, db_path)
        
        

# ---------- DELETE ----------

def test_get_missing_note_returns_none(db_path):
    assert db.get_note(999, db_path) is None


def test_delete_note_removes_it(db_path):
    note = db.add_note("Temp", "Delete me", db_path)
    db.delete_note(note["id"], db_path)
    assert db.get_note(note["id"], db_path) is None


def test_delete_missing_note_raises_error(db_path):
    with pytest.raises(ValueError):
        db.delete_note(999, db_path)