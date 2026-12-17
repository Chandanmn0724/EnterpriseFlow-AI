
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL", "gemini-4-hydrogen")

if not api_key:
    raise ValueError("Gemini API key not found in .env")

llm = ChatGoogleGenerativeAI(
    model=model,
    google_api_key=api_key,
)

if __name__ == "__main__":
    print("EnterpriseFlow AI - Gemini Test")

    question = input("\nEnter your question: ")

    try:
        response = llm.invoke(question)
        print("\nGemini Response:\n")
        print(response.content)

    except Exception as error:
        print("\nError:", error)
