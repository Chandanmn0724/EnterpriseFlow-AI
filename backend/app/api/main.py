
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

# Make backend/app available for imports
APP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_DIR))

from agents.enterprise_graph import build_enterprise_graph

# Import ticket database functions
from mcp_server.server import (
    find_ticket,
    get_all_tickets,
    update_ticket_status,
    get_support_agents,
    assign_ticket
)

app = FastAPI(
    title="EnterpriseFlow AI",
    description="Agentic IT Support Automation Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Build LangGraph workflow once
enterprise_graph = build_enterprise_graph()


# ==========================================
# REQUEST MODELS
# ==========================================

class SupportRequest(BaseModel):
    user_message: str
    employee_id: str | None = None


class TicketStatusUpdate(BaseModel):
    status: str
class TicketAssignmentRequest(BaseModel):
    agent_id: str

# ==========================================
# HOME AND HEALTH ENDPOINTS
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Welcome to EnterpriseFlow AI",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "EnterpriseFlow AI"
    }


# ==========================================
# AI SUPPORT ENDPOINT
# ==========================================

@app.post("/support")
async def support_request(request: SupportRequest):
    try:
        result = await enterprise_graph.ainvoke({
            "user_message": request.user_message,
            "employee_id": request.employee_id,
            "intent": "",
            "response": ""
        })

        return {
            "success": True,
            "employee_id": request.employee_id,
            "intent": result.get("intent"),
            "response": result.get("response")
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==========================================
# TICKET MANAGEMENT ENDPOINTS
# ==========================================

@app.get("/tickets")
def list_tickets(employee_id: str | None = None):
    """Retrieve all tickets or filter by employee ID."""

    try:
        tickets = get_all_tickets(employee_id)

        return {
            "success": True,
            "total_tickets": len(tickets),
            "tickets": tickets
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@app.get("/tickets/{ticket_id}")
def ticket_details(ticket_id: str):
    """Retrieve a ticket using its ID."""

    ticket = find_ticket(ticket_id)

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found."
        )

    return {
        "success": True,
        "ticket": ticket
    }


@app.get("/employees/{employee_id}/tickets")
def employee_tickets(employee_id: str):
    """Retrieve all tickets belonging to an employee."""

    try:
        tickets = get_all_tickets(employee_id)

        return {
            "success": True,
            "employee_id": employee_id.upper(),
            "total_tickets": len(tickets),
            "tickets": tickets
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==========================================
# UPDATE TICKET STATUS
# ==========================================

@app.patch("/tickets/{ticket_id}/status")
def change_ticket_status(
    ticket_id: str,
    request: TicketStatusUpdate
):
    try:
        updated_ticket = update_ticket_status(
            ticket_id,
            request.status
        )

        if updated_ticket is None:
            raise HTTPException(
                status_code=404,
                detail="Ticket not found."
            )

        return {
            "success": True,
            "message": "Ticket status updated successfully.",
            "ticket": updated_ticket
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# ==========================================
# SUPPORT AGENT MANAGEMENT
# ==========================================

@app.get("/agents")
def list_support_agents():
    """Retrieve all available IT support agents."""

    try:
        agents = get_support_agents()

        return {
            "success": True,
            "total_agents": len(agents),
            "agents": agents
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==========================================
# TICKET ASSIGNMENT
# ==========================================

@app.patch("/tickets/{ticket_id}/assign")
def assign_support_ticket(
    ticket_id: str,
    request: TicketAssignmentRequest
):
    try:
        updated_ticket = assign_ticket(
            ticket_id,
            request.agent_id
        )

        if updated_ticket is None:
            raise HTTPException(
                status_code=404,
                detail="Ticket not found."
            )

        return {
            "success": True,
            "message": "Ticket assigned successfully.",
            "ticket": updated_ticket
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
