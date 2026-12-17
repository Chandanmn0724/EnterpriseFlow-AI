
import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


BASE_DIR = Path(__file__).resolve().parents[3]
SERVER_PATH = BASE_DIR / "backend" / "app" / "mcp_server" / "server.py"


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)],
        env=None
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("\nMCP Connected Successfully!")

            # Test 1: Create a new ticket
            print("\n--- TEST 1: CREATE TICKET ---")

            create_result = await session.call_tool(
                "create_support_ticket",
                {
                    "employee_id": "EMP002",
                    "issue": "Company account is locked",
                    "priority": "HIGH"
                }
            )

            ticket_data = json.loads(
                create_result.content[0].text
            )

            print(json.dumps(ticket_data, indent=4))

            if not ticket_data.get("success"):
                print("Ticket creation failed.")
                return

            ticket_id = ticket_data["ticket"]["ticket_id"]

            # Test 2: Retrieve the newly created ticket
            print("\n--- TEST 2: GET NEW TICKET ---")

            details_result = await session.call_tool(
                "get_ticket_details",
                {"ticket_id": ticket_id}
            )

            details_data = json.loads(
                details_result.content[0].text
            )

            print(json.dumps(details_data, indent=4))

            # Test 3: Retrieve an older ticket from SQLite
            print("\n--- TEST 3: RETRIEVE OLD PERSISTED TICKET ---")

            old_ticket_id = "INC-3013416C"

            old_result = await session.call_tool(
                "get_ticket_details",
                {"ticket_id": old_ticket_id}
            )

            old_data = json.loads(
                old_result.content[0].text
            )

            print(json.dumps(old_data, indent=4))

            if old_data.get("success"):
                print("\nSUCCESS: Old ticket exists in SQLite!")
            else:
                print("\nOld ticket was not found.")


if __name__ == "__main__":
    asyncio.run(main())
