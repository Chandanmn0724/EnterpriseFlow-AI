
import os
from typing import TypedDict

from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END


# ==========================================
# 1. LOAD CONFIGURATION
# ==========================================

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../..")
)

load_dotenv(os.path.join(BASE_DIR, ".env"))

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL")

if not API_KEY or not MODEL_NAME:
    raise ValueError("Check GEMINI_API_KEY and GEMINI_MODEL in .env")


# ==========================================
# 2. INITIALIZE GEMINI
# ==========================================

llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0
)


# ==========================================
# 3. EXTRACT TEXT
# ==========================================

def extract_text(response):
    content = response.content

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts = []

        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))

        return "\n".join(parts)

    return str(content)


# ==========================================
# 4. DEFINE AGENT STATE
# ==========================================

class AgentState(TypedDict):
    user_message: str
    intent: str
    final_response: str


# ==========================================
# 5. INTENT CLASSIFICATION NODE
# ==========================================

def classify_intent(state: AgentState):

    prompt = f"""
    Classify this enterprise IT support request.

    Choose exactly one:
    ACCOUNT_ACCESS
    NETWORK_ISSUE
    OUTLOOK_ISSUE
    SOFTWARE_ISSUE
    OTHER

    Return only the category.

    Request: {state['user_message']}
    """

    result = llm.invoke(prompt)
    intent = extract_text(result).strip().upper()

    allowed = {
        "ACCOUNT_ACCESS",
        "NETWORK_ISSUE",
        "OUTLOOK_ISSUE",
        "SOFTWARE_ISSUE",
        "OTHER"
    }

    if intent not in allowed:
        intent = "OTHER"

    print(f"\n[CLASSIFIER] Intent detected: {intent}")

    return {"intent": intent}


# ==========================================
# 6. CONDITIONAL ROUTING FUNCTION
# ==========================================

def route_by_intent(state: AgentState):

    intent = state["intent"]

    routes = {
        "ACCOUNT_ACCESS": "account_support",
        "NETWORK_ISSUE": "network_support",
        "OUTLOOK_ISSUE": "outlook_support",
        "SOFTWARE_ISSUE": "software_support",
        "OTHER": "general_support"
    }

    selected_route = routes.get(intent, "general_support")

    print(f"[ROUTER] Selected workflow: {selected_route}")

    return selected_route


# ==========================================
# 7. COMMON RESPONSE GENERATOR
# ==========================================

def generate_support_response(state: AgentState, instructions: str):

    prompt = f"""
    You are EnterpriseFlow AI, an enterprise IT support assistant.

    Employee request:
    {state['user_message']}

    Detected intent:
    {state['intent']}

    Follow these troubleshooting guidelines:
    {instructions}

    Provide a professional, clear and helpful response.

    Rules:
    - Give practical troubleshooting steps.
    - Do not claim to have performed an action.
    - Do not invent employee or company information.
    - Escalate to the IT Service Desk when necessary.
    """

    result = llm.invoke(prompt)

    return {"final_response": extract_text(result)}


# ==========================================
# 8. SPECIALIZED SUPPORT NODES
# ==========================================

def account_support(state: AgentState):

    print("[ACCOUNT NODE] Processing account issue...")

    return generate_support_response(
        state,
        "Focus on account lockout, password reset, "
        "identity verification and account access."
    )


def network_support(state: AgentState):

    print("[NETWORK NODE] Processing network issue...")

    return generate_support_response(
        state,
        "Focus on WiFi connectivity, IP configuration, "
        "DNS, gateway, VPN and network troubleshooting."
    )


def outlook_support(state: AgentState):

    print("[OUTLOOK NODE] Processing Outlook issue...")

    return generate_support_response(
        state,
        "Focus on Outlook sign-in, profile issues, "
        "mail synchronization and application troubleshooting."
    )


def software_support(state: AgentState):

    print("[SOFTWARE NODE] Processing software issue...")

    return generate_support_response(
        state,
        "Focus on application installation, software errors, "
        "updates and compatibility."
    )


def general_support(state: AgentState):

    print("[GENERAL NODE] Processing general IT issue...")

    return generate_support_response(
        state,
        "Understand the general IT issue, suggest safe "
        "basic troubleshooting and recommend escalation if needed."
    )


# ==========================================
# 9. BUILD LANGGRAPH WORKFLOW
# ==========================================

workflow = StateGraph(AgentState)

workflow.add_node("classify_intent", classify_intent)

workflow.add_node("account_support", account_support)
workflow.add_node("network_support", network_support)
workflow.add_node("outlook_support", outlook_support)
workflow.add_node("software_support", software_support)
workflow.add_node("general_support", general_support)

workflow.add_edge(START, "classify_intent")

workflow.add_conditional_edges(
    "classify_intent",
    route_by_intent,
    {
        "account_support": "account_support",
        "network_support": "network_support",
        "outlook_support": "outlook_support",
        "software_support": "software_support",
        "general_support": "general_support"
    }
)

workflow.add_edge("account_support", END)
workflow.add_edge("network_support", END)
workflow.add_edge("outlook_support", END)
workflow.add_edge("software_support", END)
workflow.add_edge("general_support", END)

agent = workflow.compile()


# ==========================================
# 10. RUN APPLICATION
# ==========================================

def main():

    print("\n========================================")
    print("          ENTERPRISEFLOW AI")
    print("       Agentic IT Support System")
    print("========================================")

    message = input("\nEnter your IT support issue: ").strip()

    if not message:
        print("Please enter a valid request.")
        return

    initial_state = {
        "user_message": message,
        "intent": "",
        "final_response": ""
    }

    try:
        result = agent.invoke(initial_state)

        print("\n========================================")
        print("                 RESULTS")
        print("========================================")

        print("\nDetected Intent:", result["intent"])

        print("\nAI Support Response:")
        print("----------------------------------------")
        print(result["final_response"])
        print("----------------------------------------")

    except Exception as error:
        print("\nWorkflow error:", error)


if __name__ == "__main__":
    main()
