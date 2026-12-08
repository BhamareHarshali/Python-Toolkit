from typing import Annotated

from mcp.server.fastmcp import FastMCP
from pydantic import Field

import database
from audit import audited, init_audit
from permissions import requires_write
from confirmations import create_token, consume_token

# Make sure the tables exist before any tool is used
database.init_db()
init_audit()

mcp = FastMCP("personal-data")


# ---------- NOTES ----------

@mcp.tool()
@audited
@requires_write
def add_note(title: str, content: str) -> dict:
    """Save a new note with a short title and the full text content."""
    return database.add_note(title, content)


@mcp.tool()
@audited
def list_notes() -> list[dict]:
    """List all saved notes, newest first."""
    return database.list_notes()


@mcp.tool()
@audited
def search_notes(keyword: str) -> list[dict]:
    """Find notes whose title or content contains the given keyword."""
    return database.search_notes(keyword)


# ---------- EXPENSES ----------

@mcp.tool()
@audited
@requires_write
def add_expense(
    amount: Annotated[float, Field(gt=0, description="Amount spent, must be greater than 0")],
    category: Annotated[str, Field(min_length=1, description="Category such as groceries, transport, rent")],
    description: str | None = None,
    spent_on: Annotated[str | None, Field(description="Date as YYYY-MM-DD. Leave empty for today")] = None,
) -> dict:
    """Record a new expense. Use this when the user says they spent money."""
    return database.add_expense(amount, category, description, spent_on)


@mcp.tool()
@audited
def list_expenses(category: str | None = None) -> list[dict]:
    """List recorded expenses, newest first. Optionally filter by category."""
    return database.list_expenses(category)


@mcp.tool()
@audited
def get_total_expenses(category: str | None = None) -> float:
    """Get the total amount spent. Optionally limit it to one category."""
    return database.total_expenses(category)


# ---------- TASKS ----------

@mcp.tool()
@audited
@requires_write
def add_task(title: str) -> dict:
    """Add a new to-do task. New tasks start with the status 'pending'."""
    return database.add_task(title)


@mcp.tool()
@audited
def list_tasks(status: str | None = None) -> list[dict]:
    """List tasks. Optionally filter by status: 'pending' or 'done'."""
    return database.list_tasks(status)


@mcp.tool()
@audited
@requires_write
def complete_task(task_id: int) -> dict:
    """Mark the task with the given id as done."""
    return database.complete_task(task_id)

# ---------- DELETE (needs confirmation) ----------


@mcp.tool()
@audited
@requires_write
def delete_note(note_id: int, confirmation_token: str | None = None) -> dict:
    """Permanently delete a note using two-step confirmation.

    Step 1: Call with only note_id. You get a preview of the note and a
    confirmation_token. Show the preview to the user and ask if they want
    to delete it.
    Step 2: Only after the user says yes, call again with the same note_id
    and the confirmation_token.
    """
    note = database.get_note(note_id)

    if note is None:
        raise ValueError(f"No note found with id {note_id}")

    # STEP 1: Preview and generate confirmation token
    if confirmation_token is None:
        token = create_token("delete_note", note_id)

        return {
            "status": "confirmation_required",
            "note": note,
            "confirmation_token": token,
            "message": (
                "Nothing deleted yet. Ask the user to confirm, "
                "then call again with this token."
            ),
        }

    # STEP 2: Validate token before deletion
    if not consume_token(confirmation_token, "delete_note", note_id):
        raise ValueError(
            "Invalid or expired confirmation token. "
            "Start again without a token."
        )

    database.delete_note(note_id)

    return {
        "status": "deleted",
        "id": note_id
    }


if __name__ == "__main__":
    mcp.run()
