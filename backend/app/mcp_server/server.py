
from datetime import datetime, timezone
from uuid import uuid4
from pathlib import Path
import sqlite3

from mcp.server.fastmcp import FastMCP


# ==========================================
# 1. INITIALIZE MCP SERVER
# ==========================================

mcp = FastMCP("EnterpriseFlow MCP Server")


# ==========================================
# 2. SAMPLE EMPLOYEE DATABASE
# ==========================================

employees = {
    "EMP001": {
        "employee_id": "EMP001",
        "name": "Rahul Sharma",
        "department": "Engineering",
        "email": "rahul@example.com",
        "account_status": "ACTIVE"
    },
    "EMP002": {
        "employee_id": "EMP002",
        "name": "Priya Nair",
        "department": "Finance",
        "email": "priya@example.com",
        "account_status": "LOCKED"
    },
    "EMP003": {
        "employee_id": "EMP003",
        "name": "Arjun Kumar",
        "department": "IT Support",
        "email": "arjun@example.com",
        "account_status": "ACTIVE"
    }
}


# ==========================================
# 3. DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[3]
DB_PATH = BASE_DIR / "tickets.db"


def initialize_database():
    """Create the support tickets table if it does not exist."""

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                ticket_id TEXT PRIMARY KEY,
                employee_id TEXT NOT NULL,
                employee_name TEXT NOT NULL,
                issue TEXT NOT NULL,
                priority TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def initialize_assignment_schema():
    """Initialize support agents and ticket assignment."""

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.cursor()

        # Check existing ticket columns
        cursor.execute("PRAGMA table_info(tickets)")
        columns = [column[1] for column in cursor.fetchall()]

        # Add assignment column without deleting existing tickets
        if "assigned_to" not in columns:
            cursor.execute("""
                ALTER TABLE tickets
                ADD COLUMN assigned_to TEXT
            """)

        # Create support agent directory
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS support_agents (
                agent_id TEXT PRIMARY KEY,
                agent_name TEXT NOT NULL,
                department TEXT NOT NULL
            )
        """)

        # Demo support agents
        agents = [
            ("AGENT001", "Support Agent 1", "IT Support"),
            ("AGENT002", "Support Agent 2", "IT Support"),
            ("AGENT003", "Support Agent 3", "IT Support")
        ]

        cursor.executemany("""
            INSERT OR IGNORE INTO support_agents
            (agent_id, agent_name, department)
            VALUES (?, ?, ?)
        """, agents)


# Initialize database
initialize_database()
initialize_assignment_schema()


# ==========================================
# 4. TICKET DATABASE FUNCTIONS
# ==========================================

def save_ticket(ticket):
    """Save a support ticket permanently."""

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            INSERT INTO tickets (
                ticket_id,
                employee_id,
                employee_name,
                issue,
                priority,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            ticket["ticket_id"],
            ticket["employee_id"],
            ticket["employee_name"],
            ticket["issue"],
            ticket["priority"],
            ticket["status"],
            ticket["created_at"]
        ))


def find_ticket(ticket_id):
    """Retrieve a ticket using its ID."""

    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        row = connection.execute(
            "SELECT * FROM tickets WHERE ticket_id = ?",
            (ticket_id.strip().upper(),)
        ).fetchone()

        return dict(row) if row else None


def get_all_tickets(employee_id=None):
    """Retrieve all tickets, optionally filtered by employee."""

    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        if employee_id:
            rows = connection.execute(
                """
                SELECT * FROM tickets
                WHERE employee_id = ?
                ORDER BY created_at DESC
                """,
                (employee_id.strip().upper(),)
            ).fetchall()
        else:
            rows = connection.execute(
                """
                SELECT * FROM tickets
                ORDER BY created_at DESC
                """
            ).fetchall()

        return [dict(row) for row in rows]


def update_ticket_status(ticket_id, new_status):
    """Update the status of an existing ticket."""

    allowed_statuses = ["OPEN", "IN PROGRESS", "RESOLVED"]

    new_status = new_status.strip().upper()
    ticket_id = ticket_id.strip().upper()

    if new_status not in allowed_statuses:
        raise ValueError(
            "Invalid status. Use OPEN, IN PROGRESS, or RESOLVED."
        )

    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE tickets
            SET status = ?
            WHERE ticket_id = ?
            """,
            (new_status, ticket_id)
        )

        if cursor.rowcount == 0:
            return None

        row = connection.execute(
            "SELECT * FROM tickets WHERE ticket_id = ?",
            (ticket_id,)
        ).fetchone()

        return dict(row) if row else None


# ==========================================
# 5. SUPPORT AGENT FUNCTIONS
# ==========================================

def get_support_agents():
    """Retrieve all available IT support agents."""

    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT agent_id, agent_name, department
            FROM support_agents
            ORDER BY agent_id
        """).fetchall()

        return [dict(row) for row in rows]


def assign_ticket(ticket_id, agent_id):
    """Assign an existing ticket to a support agent."""

    ticket_id = ticket_id.strip().upper()
    agent_id = agent_id.strip().upper()

    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        # Verify that the ticket exists
        ticket = connection.execute(
            "SELECT * FROM tickets WHERE ticket_id = ?",
            (ticket_id,)
        ).fetchone()

        if not ticket:
            return None

        # Verify that the support agent exists
        agent = connection.execute(
            """
            SELECT * FROM support_agents
            WHERE agent_id = ?
            """,
            (agent_id,)
        ).fetchone()

        if not agent:
            raise ValueError("Support agent not found.")

        # Assign the ticket
        connection.execute(
            """
            UPDATE tickets
            SET assigned_to = ?
            WHERE ticket_id = ?
            """,
            (agent_id, ticket_id)
        )

        updated_ticket = connection.execute(
            "SELECT * FROM tickets WHERE ticket_id = ?",
            (ticket_id,)
        ).fetchone()

        return dict(updated_ticket) if updated_ticket else None


# ==========================================
# 6. TOOL: SEARCH EMPLOYEE
# ==========================================

@mcp.tool()
def search_employee(employee_id: str) -> dict:
    """Find an employee using their employee ID."""

    employee = employees.get(employee_id.strip().upper())

    if not employee:
        return {
            "success": False,
            "message": "Employee not found."
        }

    return {
        "success": True,
        "employee": employee
    }


# ==========================================
# 7. TOOL: CHECK ACCOUNT STATUS
# ==========================================

@mcp.tool()
def check_account_status(employee_id: str) -> dict:
    """Check whether an employee account is active or locked."""

    employee_id = employee_id.strip().upper()
    employee = employees.get(employee_id)

    if not employee:
        return {
            "success": False,
            "message": "Employee not found."
        }

    return {
        "success": True,
        "employee_id": employee_id,
        "account_status": employee["account_status"]
    }


# ==========================================
# 8. TOOL: CREATE SUPPORT TICKET
# ==========================================

@mcp.tool()
def create_support_ticket(
    employee_id: str,
    issue: str,
    priority: str = "MEDIUM"
) -> dict:
    """Create and permanently save an IT support ticket."""

    employee_id = employee_id.strip().upper()
    priority = priority.strip().upper()

    if employee_id not in employees:
        return {
            "success": False,
            "message": "Employee not found."
        }

    if not issue or not issue.strip():
        return {
            "success": False,
            "message": "Issue description cannot be empty."
        }

    if priority not in {"LOW", "MEDIUM", "HIGH"}:
        return {
            "success": False,
            "message": "Priority must be LOW, MEDIUM or HIGH."
        }

    ticket_id = f"INC-{uuid4().hex[:8].upper()}"

    ticket = {
        "ticket_id": ticket_id,
        "employee_id": employee_id,
        "employee_name": employees[employee_id]["name"],
        "issue": issue.strip(),
        "priority": priority,
        "status": "OPEN",
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    save_ticket(ticket)

    return {
        "success": True,
        "message": "Support ticket created successfully.",
        "ticket": ticket
    }


# ==========================================
# 9. TOOL: GET TICKET DETAILS
# ==========================================

@mcp.tool()
def get_ticket_details(ticket_id: str) -> dict:
    """Retrieve a support ticket using its ticket ID."""

    ticket = find_ticket(ticket_id)

    if not ticket:
        return {
            "success": False,
            "message": "Ticket not found."
        }

    return {
        "success": True,
        "ticket": ticket
    }


# ==========================================
# 10. TOOL: LIST SUPPORT TICKETS
# ==========================================

@mcp.tool()
def list_support_tickets(employee_id: str = "") -> dict:
    """List all tickets or filter tickets by employee ID."""

    tickets = get_all_tickets(employee_id or None)

    return {
        "success": True,
        "total_tickets": len(tickets),
        "tickets": tickets
    }


# ==========================================
# 11. START MCP SERVER
# ==========================================

if __name__ == "__main__":
    mcp.run(transport="stdio")
