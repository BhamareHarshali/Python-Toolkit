# Personal Data MCP Server

An MCP (Model Context Protocol) server that lets an AI assistant manage my notes,
expenses, and tasks, with security controls built in: permission scopes, an audit
log, and two-step confirmation for destructive actions.

## Project demonstrations

### MCP connection
![MCP Connection](docs/gif_segments/02_mcp_connection.gif)

### Live features
![Live Features](docs/gif_segments/03_live_features.gif)

### Docker deployment
![Docker Demo](docs/gif_segments/04_docker.gif)

[Watch the complete project demonstration](docs/personal_mcp_server_final.mp4)

## Why this project

AI assistants are only useful with access to real data, but access without controls
is risky. This project shows how to expose personal data to an AI safely:
least-privilege defaults, a full record of every action, and a deliberate process
for irreversible changes.

## Key features

- **Personal data management:** notes, tasks, and expenses stored in SQLite.
- **MCP integration:** 10 tools exposed to any MCP client such as Claude Desktop.
- **Permission scopes:** read-only by default, write access only when enabled.
- **Audit logging:** every tool call recorded as `success`, `error`, or `denied`.
- **Two-step delete:** a preview plus a one-time code that expires after 2 minutes.
- **Input validation:** Pydantic checks plus database `CHECK` constraints.
- **Docker packaging:** runs in a container as a non-root user, data kept in a volume.

## Architecture


                 AI Assistant
                (Claude Desktop)
                       |
                       | MCP Protocol (STDIO)
                       v
                Python MCP Server
                   (server.py)
                       |
          +------------+------------+
          |            |            |
          v            v            v
       Notes          Tasks       Expenses
          |            |            |
          +------------+------------+
                       |
                       v
                SQLite Database
                  (database.py)
                       |
          +------------+------------+
          |                         |
          v                         v
     Permission System          Audit Log
     (permissions.py)           (audit.py)

                       ^
                       |
              Delete Confirmation
               (confirmations.py)

## Available tools

| Area | Tool | Description |
|---|---|---|
| Notes | `add_note` | Save a new note |
| Notes | `list_notes` | List all notes, newest first |
| Notes | `search_notes` | Find notes by keyword |
| Notes | `delete_note` | Delete a note using two-step confirmation |
| Expenses | `add_expense` | Record an expense (amount must be positive) |
| Expenses | `list_expenses` | List expenses, optionally by category |
| Expenses | `get_total_expenses` | Total spending, optionally by category |
| Tasks | `add_task` | Add a task (starts as pending) |
| Tasks | `list_tasks` | List tasks, optionally by status |
| Tasks | `complete_task` | Mark a task as done |

## Security design

- **Read-only by default.** Write tools run only when `MCP_MODE=read-write` is set.
  Any other value, including typos, falls back to read-only.
- **Audit log.** Every tool call is recorded with time, tool, arguments, and status.
- **Two-step delete.** `delete_note` first returns a preview and a one-time code.
  The code expires after 2 minutes, works once, and is tied to one note.
- **Input validation.** Pydantic rejects bad input (for example, a negative expense)
  before it reaches the database, and the database has its own `CHECK` constraints.
- **Safe SQL.** All queries are parameterized, and a test confirms an injection
  attempt does nothing.
- **Container hardening.** The Docker image runs as a non-root user.

### Known limitations

- The server cannot force an AI to ask the human before confirming a delete. The
  two-step flow makes deletes deliberate and visible, and the MCP client's permission
  prompt remains the human checkpoint.
- Calls rejected by Pydantic validation never reach the tool code, so they are not
  written to the audit log.
- Delete confirmation codes are stored in memory and reset when the server restarts.

## Run it

### With Docker (recommended)

```bash
docker build -t personal-mcp-server .
docker run -i --rm -v personal-mcp-data:/data -e MCP_MODE=read-write personal-mcp-server
```

Omit `-e MCP_MODE=read-write` to run in read-only mode. Data is stored in the
`personal-mcp-data` volume, so it survives container restarts.

### Connect to Claude Desktop

Add this to `claude_desktop_config.json`, then fully quit and reopen Claude Desktop:

```json
{
  "mcpServers": {
    "personal-data": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "-v", "personal-mcp-data:/data",
               "-e", "MCP_MODE=read-write", "personal-mcp-server"]
    }
  }
}
```

### Without Docker

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1      # Windows PowerShell
pip install -r requirements.txt
python server.py
```

Test it with the MCP Inspector:

```bash
npx @modelcontextprotocol/inspector -e MCP_MODE=read-write python server.py
```

## Tests

```bash
pip install pytest
pytest -v
```

21 tests cover the database layer, permission scopes, and confirmation tokens.

## Project structure

```text
personal-mcp-server/
|-- server.py
|-- database.py
|-- permissions.py
|-- audit.py
|-- confirmations.py
|-- test_database.py
|-- test_permissions.py
|-- test_confirmations.py
|-- docs/
|   |-- gif_segments/
|   |   |-- 02_mcp_connection.gif
|   |   |-- 03_live_features.gif
|   |   |-- 04_docker.gif
|   |-- personal_mcp_server_final.mp4
|-- Dockerfile
|-- .dockerignore
|-- .gitignore
|-- requirements.txt
|-- README.md
```

## Stack

Python 3.11, MCP Python SDK 1.30.0 (FastMCP), SQLite, Pydantic, pytest, Docker.

## What I learned

- An MCP server launched by a client starts in a different environment than my
  terminal, so I learned to pass settings (like the Python path and `MCP_MODE`)
  explicitly through the client config.
- STDIO servers must never `print()`, because stdout carries the protocol messages.
- A safe default (read-only) matters more than a good warning.

## Future improvements

- Log delete previews as a separate status from completed deletes
- Add a currency field to expenses
- Add GitHub Actions to run the tests automatically

## Author

**Harshali Bhamare**

GitHub: [BhamareHarshali](https://github.com/BhamareHarshali)

LinkedIn: [Harshali Bhamare](https://linkedin.com/in/harshali-bhamare-157966354/)
