# Personal MCP Server

A secure, local personal data management server built with Python, SQLite, and the Model Context Protocol (MCP).

This project allows AI assistants such as Claude Desktop to interact with personal data through structured MCP tools, with permission controls, audit logging, input validation, and confirmation before deleting records.

## Project Overview

The Personal MCP Server connects an AI assistant to a local SQLite database.

Instead of directly accessing the database, the AI assistant communicates through MCP tools exposed by the Python server.

The server controls which operations are allowed and records tool activity in an audit log.

## Key Features

- **Personal Data Management:** Manage notes, tasks, and expenses.
- **MCP Integration:** Connect AI assistants through the Model Context Protocol.
- **SQLite Database:** Store information locally.
- **Input Validation:** Reject invalid inputs and unsafe operations.
- **Permission Management:** Support read-only and read-write modes.
- **Audit Logging:** Record successful, denied, and failed operations.
- **Delete Confirmation:** Require a valid confirmation token before deleting notes.
- **Token Expiration:** Reject expired deletion confirmation tokens.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Backend development |
| MCP SDK 1.30.0 | AI assistant integration |
| SQLite | Local database |
| Pydantic | Input validation |
| Pytest / Python tests | Testing |

## Architecture

```text
       AI Assistant
      (Claude Desktop)
             |
             | MCP Protocol
             v
       Python MCP Server
          (server.py)
             |
      +------+------+
      |      |      |
      v      v      v
   Notes   Tasks  Expenses
      |      |      |
      +------+------+
             |
             v
       SQLite Database
             |
      +------+------+
      |             |
      v             v
 Permission     Audit Log
   System
```

## Security Features

### 1. Permission Control
- Read-only mode is the default.
- Write operations require read-write mode.
- Unauthorized write requests are rejected.

### 2. Audit Logging
Records tool activity, including successful operations, denied requests, and errors.

### 3. Delete Confirmation
- First request generates a deletion preview.
- A confirmation token is generated.
- The token expires after two minutes.
- A valid confirmation is required before deletion.

### 4. Input Validation
Validates user inputs and rejects invalid expense amounts and unsafe inputs.

## Project Structure

```text
personal-mcp-server/
│
├── server.py
├── database.py
├── permissions.py
├── audit.py
├── test_database.py
├── test_permissions.py
├── requirements.txt
├── .gitignore
│
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd personal-mcp-server
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Claude Desktop

Add the MCP server configuration to your Claude Desktop configuration file, using the correct absolute paths to your Python executable and `server.py`.

### 6. Run and test

Start Claude Desktop and verify that the Personal MCP Server is connected and its tools are available.

## Testing

The project includes tests for database operations and permission controls.

The implementation has passed 15 tests during development.

## Future Improvements

- Docker containerization
- Improved deployment documentation
- Additional automated security tests
- Production-ready configuration management

## Author

**Harshali Bhamare**

GitHub: [BhamareHarshali](https://github.com/BhamareHarshali)

LinkedIn: [Harshali Bhamare](https://linkedin.com/in/harshali-bhamare-157966354/)

---

Built as a hands-on project to explore secure AI integrations using the Model Context Protocol.

