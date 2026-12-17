
import asyncio
import sys
from pathlib import Path

from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage

# Import the RAG search function
BASE_DIR = Path(__file__).resolve().parents[3]

sys.path.insert(0, str(BASE_DIR / "backend" / "app"))

from rag.rag_pipeline import search_knowledge


# Configure local Qwen model
llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0
)

async def ask_enterpriseflow(question: str):

    # Step 1: Retrieve relevant IT documentation
    documents = search_knowledge(question, k=3)

    if not documents:
        return "I could not find relevant information in the IT knowledge base. Please contact IT support."

    # Step 2: Combine retrieved documents
    context = "\n\n".join(
        document.page_content
        for document in documents
    )

    # Step 3: Prepare instructions for Qwen
    system_prompt = """
    You are EnterpriseFlow AI, an IT support assistant.

    Answer employee questions using only the supplied
    IT support documentation.

    Rules:
    - Give clear, simple troubleshooting steps.
    - Do not invent instructions.
    - If the documentation does not contain the answer,
      say that the information is unavailable.
    - Recommend contacting IT support when appropriate.
    """

    # Step 4: Generate an answer using Qwen
    response = await llm.ainvoke([
        SystemMessage(content=system_prompt),
        HumanMessage(
            content=f"""
            Employee question:
            {question}

            Retrieved IT documentation:
            {context}

            Provide a helpful answer based on this documentation.
            """
        )
    ])

    return response.content

async def main():

    print("\n====================================")
    print("   ENTERPRISEFLOW AI - RAG ASSISTANT")
    print("====================================")

    question = "How can I request a salary increase?"
    print("\nEmployee question:")
    print(question)

    answer = await ask_enterpriseflow(question)

    print("\nEnterpriseFlow AI response:")
    print(answer)


if __name__ == "__main__":
    asyncio.run(main())
