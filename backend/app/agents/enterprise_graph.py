
import asyncio
import sys
from pathlib import Path
from typing import TypedDict, Optional

from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END


# ==========================================
# 1. PROJECT PATHS AND IMPORTS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[3]

APP_DIR = BASE_DIR / "backend" / "app"

sys.path.insert(0, str(APP_DIR))

from rag.rag_pipeline import search_knowledge

from knowledge_graph.knowledge_graph_tools import (
    search_employee_in_graph
)

from agents.mcp_integration import (
    account_support_node as mcp_account_support_node
)


# ==========================================
# 2. LOCAL AI MODEL
# ==========================================

llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0
)


# ==========================================
# 3. LANGGRAPH STATE
# ==========================================

class EnterpriseState(TypedDict):
    user_message: str
    employee_id: Optional[str]
    intent: Optional[str]
    response: Optional[str]


# ==========================================
# 4. INTENT CLASSIFICATION
# ==========================================

def classify_intent(state: EnterpriseState):

    user_message = state["user_message"]

    prompt = f"""
    You are an intent classifier for an enterprise IT support assistant.

    Classify the employee request into exactly ONE category:

    ACCOUNT - Account locked, password reset, login problems.

    IT_SUPPORT - VPN, network, Wi-Fi, DNS, Outlook,
                 software and technical troubleshooting.

    KNOWLEDGE_GRAPH - Employee lookup, employee details,
                      employee department and employee information.

    OTHER - Anything unrelated to enterprise IT support.

    Employee request: {user_message}

    Return ONLY one category:
    ACCOUNT, IT_SUPPORT, KNOWLEDGE_GRAPH, or OTHER.
    """

    result = llm.invoke(prompt)

    intent = result.content.strip().upper()

    if "KNOWLEDGE_GRAPH" in intent:
        intent = "KNOWLEDGE_GRAPH"

    elif "ACCOUNT" in intent:
        intent = "ACCOUNT"

    elif "IT_SUPPORT" in intent:
        intent = "IT_SUPPORT"

    else:
        intent = "OTHER"

    print(f"\nDetected intent: {intent}")

    return {"intent": intent}


# ==========================================
# 5. RAG SUPPORT NODE
# ==========================================

def rag_support_node(state: EnterpriseState):

    question = state["user_message"]

    print("\nSearching IT knowledge base...")

    documents = search_knowledge(question, k=3)

    if not documents:

        return {
            "response": (
                "I could not find relevant information in the "
                "IT knowledge base. Please contact IT support."
            )
        }

    context = "\n\n".join(
        document.page_content
        for document in documents
    )

    prompt = f"""
    You are EnterpriseFlow AI, an enterprise IT support assistant.

    Answer using only the supplied documentation.
    Give clear troubleshooting steps.
    Do not invent instructions.
    If the documentation does not contain the answer,
    say the information is unavailable.

    Employee question:
    {question}

    IT documentation:
    {context}
    """

    result = llm.invoke(prompt)

    return {"response": result.content}


# ==========================================
# 6. MCP ACCOUNT SUPPORT NODE
# ==========================================

async def account_support_handler(state: EnterpriseState):

    employee_id = state.get("employee_id")

    if not employee_id:

        return {
            "response": (
                "Please provide your employee ID "
                "so I can check your account."
            )
        }

    print("\nConnecting to MCP account support...")

    result = await mcp_account_support_node({

        "user_message": state["user_message"],
        "employee_id": employee_id,
        "account_status": "",
        "ticket_id": "",
        "final_response": ""

    })

    return {
        "response": result.get(
            "final_response",
            "Unable to process your account request."
        )
    }


# ==========================================
# 7. KNOWLEDGE GRAPH NODE
# ==========================================

def knowledge_graph_node(state: EnterpriseState):

    employee_id = state.get("employee_id")

    if not employee_id:

        return {
            "response": (
                "Please provide an employee ID to search "
                "the EnterpriseFlow Knowledge Graph."
            )
        }

    print("\nSearching EnterpriseFlow Knowledge Graph...")

    result = search_employee_in_graph(employee_id)

    if not result.get("success"):

        return {
            "response": result.get(
                "message",
                "Employee not found."
            )
        }

    employee = result["employee"]

    response = (
        f"Employee Name: {employee['name']}\n"
        f"Employee ID: {employee['employee_id']}\n"
        f"Department: {employee['department']}\n"
        f"Account Status: {employee['account_status']}"
    )

    return {"response": response}


# ==========================================
# 8. OTHER REQUEST NODE
# ==========================================

def other_support_node(state: EnterpriseState):

    return {
        "response": (
            "I am EnterpriseFlow AI, an enterprise IT support assistant. "
            "I can help with account problems, VPN, network, Wi-Fi, "
            "Outlook and employee information. "
            "I do not currently have information to answer this request."
        )
    }


# ==========================================
# 9. CONDITIONAL ROUTING
# ==========================================

def route_request(state: EnterpriseState):

    intent = state["intent"]

    if intent == "ACCOUNT":
        return "account_support"

    elif intent == "IT_SUPPORT":
        return "rag_support"

    elif intent == "KNOWLEDGE_GRAPH":
        return "knowledge_graph"

    else:
        return "other_support"


# ==========================================
# 10. BUILD LANGGRAPH WORKFLOW
# ==========================================

def build_enterprise_graph():

    workflow = StateGraph(EnterpriseState)

    workflow.add_node("classify_intent", classify_intent)

    workflow.add_node(
        "account_support",
        account_support_handler
    )

    workflow.add_node(
        "rag_support",
        rag_support_node
    )

    workflow.add_node(
        "knowledge_graph",
        knowledge_graph_node
    )

    workflow.add_node(
        "other_support",
        other_support_node
    )

    workflow.add_edge(START, "classify_intent")

    workflow.add_conditional_edges(
        "classify_intent",
        route_request,
        {
            "account_support": "account_support",
            "rag_support": "rag_support",
            "knowledge_graph": "knowledge_graph",
            "other_support": "other_support"
        }
    )

    workflow.add_edge("account_support", END)
    workflow.add_edge("rag_support", END)
    workflow.add_edge("knowledge_graph", END)
    workflow.add_edge("other_support", END)

    return workflow.compile()


# ==========================================
# 11. RUN ENTERPRISEFLOW AI
# ==========================================

async def main():

    app = build_enterprise_graph()

    print("\n========================================")
    print("       ENTERPRISEFLOW AI")
    print("   AGENTIC IT SUPPORT PLATFORM")
    print("========================================")

    user_message = input(
        "\nEmployee: "
    ).strip()

    if not user_message:
        print("Please enter a support request.")
        return

    employee_id = input(
        "Employee ID (press Enter if not applicable): "
    ).strip()

    initial_state = {
        "user_message": user_message,
        "employee_id": employee_id or None,
        "intent": None,
        "response": None
    }

    print("\nProcessing your request...")

    result = await app.ainvoke(initial_state)

    print("\n========================================")
    print("       ENTERPRISEFLOW AI RESPONSE")
    print("========================================")

    print("\nDetected category:", result["intent"])

    print("\nAI Response:")
    print(result["response"])

    print("\n========================================")


if __name__ == "__main__":
    asyncio.run(main())
