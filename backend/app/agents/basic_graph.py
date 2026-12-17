
import os
from typing import TypedDict

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END


# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

# Locate the root project .env file
BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../..")
)

load_dotenv(os.path.join(BASE_DIR, ".env"))

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing. Please check your root .env file."
    )

if not MODEL_NAME:
    raise ValueError(
        "GEMINI_MODEL is missing. Please check your root .env file."
    )


# ==========================================
# 2. INITIALIZE GEMINI
# ==========================================

llm = ChatGoogleGenerativeAI(
    model=MODEL_NAME,
    google_api_key=API_KEY,
)


# ==========================================
# 3. EXTRACT TEXT FROM GEMINI RESPONSE
# ==========================================

def extract_text(response):
    content = response.content

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = []

        for block in content:
            if isinstance(block, dict):
                if block.get("type") == "text":
                    text_parts.append(block.get("text", ""))

        return "\n".join(text_parts)

    return str(content)


# ==========================================
# 4. DEFINE AGENT STATE
# ==========================================

class AgentState(TypedDict):
    user_message: str
    intent: str
    final_response: str


# ==========================================
# 5. NODE 1: INTENT CLASSIFICATION
# ==========================================

def classify_intent(state: AgentState):

    prompt = f"""
    You are an enterprise IT support intent classifier.

    Identify the intent of the employee's IT support request.

    Choose exactly one category from:

    ACCOUNT_ACCESS
    NETWORK_ISSUE
    OUTLOOK_ISSUE
    SOFTWARE_ISSUE
    OTHER

    Return only the category name.

    Employee request:
    {state['user_message']}
    """

    result = llm.invoke(prompt)

    intent = extract_text(result).strip().upper()

    allowed_intents = {
        "ACCOUNT_ACCESS",
        "NETWORK_ISSUE",
        "OUTLOOK_ISSUE",
        "SOFTWARE_ISSUE",
        "OTHER",
    }

    if intent not in allowed_intents:
        intent = "OTHER"

    print(f"\n[Agent] Detected intent: {intent}")

    return {
        "intent": intent
    }


# ==========================================
# 6. NODE 2: RESPONSE GENERATION
# ==========================================

def generate_response(state: AgentState):

    prompt = f"""
    You are EnterpriseFlow AI, an enterprise IT support assistant.

    Employee request:
    {state['user_message']}

    Detected intent:
    {state['intent']}

    Provide a clear, professional and helpful troubleshooting response.

    Important rules:
    - Give practical troubleshooting steps.
    - Use simple language.
    - Do not claim to have performed any account changes.
    - Do not invent employee information.
    - Recommend contacting the IT Service Desk when necessary.
    """

    result = llm.invoke(prompt)

    response_text = extract_text(result)

    print("\n[Agent] Response generated successfully.")

    return {
        "final_response": response_text
    }


# ==========================================
# 7. BUILD LANGGRAPH WORKFLOW
# ==========================================

workflow = StateGraph(AgentState)

# Register nodes
workflow.add_node(
    "classify_intent",
    classify_intent
)

workflow.add_node(
    "generate_response",
    generate_response
)

# Connect nodes
workflow.add_edge(
    START,
    "classify_intent"
)

workflow.add_edge(
    "classify_intent",
    "generate_response"
)

workflow.add_edge(
    "generate_response",
    END
)

# Compile graph
agent = workflow.compile()


# ==========================================
# 8. RUN ENTERPRISEFLOW AI
# ==========================================

def main():

    print("\n========================================")
    print("          ENTERPRISEFLOW AI")
    print("       Agentic IT Support System")
    print("========================================")

    message = input("\nEnter your IT support issue: ").strip()

    if not message:
        print("\nPlease enter a valid support request.")
        return

    initial_state = {
        "user_message": message,
        "intent": "",
        "final_response": "",
    }

    try:
        result = agent.invoke(initial_state)

        print("\n========================================")
        print("             AI RESULTS")
        print("========================================")

        print("\nDetected Intent:")
        print(result["intent"])

        print("\nAI Support Response:")
        print("----------------------------------------")
        print(result["final_response"])
        print("----------------------------------------")

    except Exception as error:
        print("\nAn error occurred while processing your request.")
        print("Error:", error)


if __name__ == "__main__":
    main()
