
import asyncio
import json
import sys
from pathlib import Path
from typing import TypedDict

from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, START, END

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# =====================================================
# 1. PROJECT CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parents[3]

SERVER_PATH = (
    BASE_DIR / "backend" / "app" / "mcp" / "server.py"
)

llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0
)


# =====================================================
# 2. AGENT STATE
# =====================================================

class AgentState(TypedDict):
    user_message: str
    employee_id: str
    tool_name: str
    tool_arguments: dict
    tool_result: dict
    final_response: str


# =====================================================
# 3. AI TOOL SELECTION
# =====================================================

async def select_tool(state: AgentState):

    system_prompt = """
    You are an IT support assistant.

    Select exactly ONE tool based on the employee's request.

    Available tools:

    1. search_employee
       Use when the employee wants employee information.

    2. check_account_status
       Use when the employee wants account status
       or reports login/account access problems.

    3. create_support_ticket
       Use when the employee explicitly requests a ticket.

    4. get_ticket_details
       Use when the employee wants existing ticket details.

    Extract the required arguments from the request.

    For search_employee:
    {"employee_id": "EMP002"}

    For check_account_status:
    {"employee_id": "EMP002"}

    For create_support_ticket:
    {
        "employee_id": "EMP002",
        "issue": "Company account is locked",
        "priority": "HIGH"
    }

    For get_ticket_details:
    {"ticket_id": "INC-12345678"}

    Return ONLY valid JSON in this format:

    {
        "tool_name": "tool_name",
        "arguments": {}
    }

    Do not invent employee IDs or ticket IDs.
    If a required ID is missing, return:

    {
        "tool_name": "missing_information",
        "arguments": {}
    }
    """

    response = await llm.ainvoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=state["user_message"])
    ])

    response_text = response.content.strip()

    if response_text.startswith("```"):
        response_text = response_text.replace("```json", "")
        response_text = response_text.replace("```", "").strip()

    try:
        decision = json.loads(response_text)

    except json.JSONDecodeError:
        return {
            "tool_name": "missing_information",
            "tool_arguments": {}
        }

    return {
        "tool_name": decision.get("tool_name", "missing_information"),
        "tool_arguments": decision.get("arguments", {})
    }


# =====================================================
# 4. MCP TOOL EXECUTION
# =====================================================

async def execute_tool(state: AgentState):

    tool_name = state["tool_name"]
    tool_arguments = state["tool_arguments"]

    allowed_tools = {
        "search_employee",
        "check_account_status",
        "create_support_ticket",
        "get_ticket_details"
    }

    if tool_name not in allowed_tools:
        return {
            "tool_result": {
                "success": False,
                "message": "Invalid tool selection or required information is missing."
            }
        }

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)],
        env=None
    )

    try:
        async with stdio_client(server_params) as (read, write):

            async with ClientSession(read, write) as session:

                await session.initialize()

                result = await session.call_tool(
                    tool_name,
                    tool_arguments
                )

                print("\n--- MCP DEBUG INFORMATION ---")
                print("Selected tool:", tool_name)
                print("Is error:", result.isError)
                print("Response content:", repr(result.content))

                if result.isError:
                    return {
                        "tool_result": {
                            "success": False,
                            "message": "MCP tool execution failed."
                        }
                    }

                # Use structured content if available
                structured = getattr(
                    result, "structuredContent", None
                )

                if isinstance(structured, dict):
                    return {
                        "tool_result": structured
                    }

                # Otherwise parse text response
                for item in result.content:

                    if hasattr(item, "text") and item.text.strip():

                        try:
                            parsed_result = json.loads(item.text)

                            return {
                                "tool_result": parsed_result
                            }

                        except json.JSONDecodeError:
                            continue

                return {
                    "tool_result": {
                        "success": False,
                        "message": "Could not parse MCP response."
                    }
                }

    except Exception as error:

        print("\nMCP execution error:", str(error))

        return {
            "tool_result": {
                "success": False,
                "message": "Unable to communicate with the MCP server."
            }
        }


# =====================================================
# 5. GENERATE FINAL RESPONSE
# =====================================================

async def generate_response(state: AgentState):

    user_message = state["user_message"]
    tool_name = state["tool_name"]
    tool_result = state["tool_result"]

    system_prompt = """
    You are EnterpriseFlow AI, an IT support assistant.

    Explain the tool result clearly and professionally.

    Rules:
    - Use only information from the tool result.
    - Do not invent employee information.
    - Do not invent ticket IDs.
    - If the tool reports failure, explain the failure.
    - Keep the response short and helpful.
    """

    response = await llm.ainvoke([
        SystemMessage(content=system_prompt),
        HumanMessage(
            content=f"""
            Employee request: {user_message}

            Tool executed: {tool_name}

            Tool result: {json.dumps(tool_result)}

            Generate the final response for the employee.
            """
        )
    ])

    return {
        "final_response": response.content
    }


# =====================================================
# 6. BUILD LANGGRAPH WORKFLOW
# =====================================================

def build_agent():

    workflow = StateGraph(AgentState)

    workflow.add_node("select_tool", select_tool)
    workflow.add_node("execute_tool", execute_tool)
    workflow.add_node("generate_response", generate_response)

    workflow.add_edge(START, "select_tool")
    workflow.add_edge("select_tool", "execute_tool")
    workflow.add_edge("execute_tool", "generate_response")
    workflow.add_edge("generate_response", END)

    return workflow.compile()


# =====================================================
# 7. MAIN TEST FUNCTION
# =====================================================

async def main():

    app = build_agent()

    test_request = {
        "user_message": (
            "Show me the details of ticket INC-D4351D07"
        ),
        "employee_id": "EMP002",
        "tool_name": "",
        "tool_arguments": {},
        "tool_result": {},
        "final_response": ""
    }

    print("\n====================================")
    print("   ENTERPRISEFLOW AI - INTELLIGENT AGENT")
    print("====================================")

    print("\nEmployee request:")
    print(test_request["user_message"])

    result = await app.ainvoke(test_request)

    print("\nAI selected tool:")
    print(result["tool_name"])

    print("\nTool arguments:")
    print(json.dumps(result["tool_arguments"], indent=4))

    print("\nMCP tool result:")
    print(json.dumps(result["tool_result"], indent=4))

    print("\nFinal AI response:")
    print(result["final_response"])


# =====================================================
# 8. APPLICATION ENTRY POINT
# =====================================================

if __name__ == "__main__":
    asyncio.run(main())
