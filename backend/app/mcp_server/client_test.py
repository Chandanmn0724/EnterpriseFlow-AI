
import asyncio
import sys
import json
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# Locate server.py
BASE_DIR = Path(__file__).resolve().parents[3]
SERVER_PATH = BASE_DIR / "backend" / "app" / "mcp" / "server.py"


async def main():

    print("\n====================================")
    print("   ENTERPRISEFLOW AI - MCP CLIENT")
    print("====================================")

    # Configure the MCP server process
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)],
        env=None
    )

    # Connect to the MCP server
    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("\n[MCP] Connected successfully!")

            # Discover available tools
            tools_result = await session.list_tools()

            print("\nAvailable MCP tools:")

            for tool in tools_result.tools:
                print(f"- {tool.name}: {tool.description}")

            # Test 1: Search employee
            print("\n--- TEST 1: EMPLOYEE SEARCH ---")

            employee_result = await session.call_tool(
                "search_employee",
                {"employee_id": "EMP002"}
            )

            print(employee_result.content)

            # Test 2: Check account status
            print("\n--- TEST 2: ACCOUNT STATUS ---")

            account_result = await session.call_tool(
                "check_account_status",
                {"employee_id": "EMP002"}
            )

            print(account_result.content)

            # Test 3: Create support ticket
            print("\n--- TEST 3: CREATE SUPPORT TICKET ---")

            ticket_result = await session.call_tool(
                "create_support_ticket",
                {
                    "employee_id": "EMP002",
                    "issue": "Company account is locked",
                    "priority": "HIGH"
                }
            )

            print(ticket_result.content)

            # Test 4: Get ticket details
            print("\n--- TEST 4: GET TICKET DETAILS ---")

            ticket_data = json.loads(
                ticket_result.content[0].text
            )

            ticket_id = ticket_data["ticket"]["ticket_id"]

            details_result = await session.call_tool(
                "get_ticket_details",
                {"ticket_id": ticket_id}
            )

            print(details_result.content)


if __name__ == "__main__":
    asyncio.run(main())
