
import os
from pathlib import Path

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document


# Locate project directories
BASE_DIR = Path(__file__).resolve().parents[3]

KNOWLEDGE_BASE = (
    BASE_DIR / "backend" / "data" / "knowledge_base"
)

CHROMA_PATH = BASE_DIR / "chroma_db"


# Configure local embedding model
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


def load_documents():

    documents = []

    for file_path in KNOWLEDGE_BASE.glob("*.txt"):

        text = file_path.read_text(encoding="utf-8")

        documents.append(
            Document(
                page_content=text,
                metadata={"source": file_path.name}
            )
        )

    return documents


def build_vector_store():

    documents = load_documents()

    if not documents:
        raise ValueError(
            "No knowledge documents found in the knowledge_base folder."
        )

    # Split documents into smaller chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    chunks = splitter.split_documents(documents)

    # Create ChromaDB vector store
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(CHROMA_PATH),
        collection_name="enterpriseflow_knowledge"
    )

    return vector_store


def search_knowledge(question: str, k: int = 3):

    vector_store = Chroma(
        collection_name="enterpriseflow_knowledge",
        persist_directory=str(CHROMA_PATH),
        embedding_function=embeddings
    )

    results = vector_store.similarity_search(
        question,
        k=k
    )

    return results


if __name__ == "__main__":

    print("\nBuilding EnterpriseFlow AI Knowledge Base...")

    vector_store = build_vector_store()

    print("\nKnowledge base created successfully!")

    question = "How do I troubleshoot VPN connection problems?"

    print("\nSearch question:")
    print(question)

    results = search_knowledge(question)

    print("\nRetrieved knowledge:")

    for index, document in enumerate(results, start=1):

        print(f"\nResult {index}:")
        print(document.page_content)
        print("Source:", document.metadata.get("source"))
