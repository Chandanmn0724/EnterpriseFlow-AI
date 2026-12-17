
import asyncio
import json
import sys
from pathlib import Path
from typing import TypedDict, Optional

from langgraph.graph import StateGraph, START, END

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# Locate the MCP server
BASE_DIR = Path(__file__).resolve().parents[3]
SERVER_PATH = BASE_DIR / "backend" / "app" / "mcp_server" / "server.py"


# Define the information passed through LangGraph
class AgentState(TypedDict):
    user_message: str
    employee_id: str
    account_status: str
    ticket_id: str
    final_response: str



async def call_mcp_tool(tool_name: str, arguments: dict):
    """
    Connect to the MCP server and execute a requested tool.
    """

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)],
        env=None
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            result = await session.call_tool(
                tool_name,
                arguments
            )

            # Convert MCP response into a Python dictionary
            response_text = result.content[0].text

            return json.loads(response_text)


async def account_support_node(state: AgentState):

    employee_id = state["employee_id"]

    # Step 1: Check employee account
    account_result = await call_mcp_tool(
        "check_account_status",
        {"employee_id": employee_id}
    )

    if not account_result.get("success"):
        return {
            "account_status": "UNKNOWN",
            "final_response": account_result.get(
                "message", "Employee not found."
            )
        }

    account_status = account_result["account_status"]

    # Step 2: Create ticket if account is locked
    if account_status == "LOCKED":

        ticket_result = await call_mcp_tool(
            "create_support_ticket",
            {
                "employee_id": employee_id,
                "issue": state["user_message"],
                "priority": "HIGH"
            }
        )

        if ticket_result.get("success"):
            ticket_id = ticket_result["ticket"]["ticket_id"]

            return {
                "account_status": account_status,
                "ticket_id": ticket_id,
                "final_response": (
                    f"Your account is locked. "
                    f"A HIGH priority support ticket "
                    f"has been created. Ticket ID: {ticket_id}"
                )
            }

        return {
            "account_status": account_status,
            "final_response": ticket_result.get(
                "message", "Unable to create support ticket."
            )
        }

    # Step 3: Respond if account is active
    return {
        "account_status": account_status,
        "ticket_id": "",
        "final_response": (
            "Your account is active. "
            "Your issue may require further investigation."
        )
    }


# Build the LangGraph workflow
def build_graph():

    workflow = StateGraph(AgentState)

    # Register the account support node
    workflow.add_node(
        "account_support",
        account_support_node
    )

    # Define workflow entry and exit
    workflow.add_edge(START, "account_support")
    workflow.add_edge("account_support", END)

    return workflow.compile()

async def main():

    app = build_graph()

    # Example employee support request
    initial_state = {
        "user_message": "My company account is locked. I cannot log in.",
        "employee_id": "EMP002",
        "account_status": "",
        "ticket_id": "",
        "final_response": ""
    }

    print("\n====================================")
    print("   ENTERPRISEFLOW AI - AGENT")
    print("====================================")

    print("\nEmployee request:")
    print(initial_state["user_message"])

    # Execute LangGraph
    result = await app.ainvoke(initial_state)

    print("\nAccount status:")
    print(result["account_status"])

    print("\nTicket ID:")
    print(result["ticket_id"])

    print("\nAI response:")
    print(result["final_response"])


if __name__ == "__main__":
    asyncio.run(main())

