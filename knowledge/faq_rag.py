
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from dotenv import load_dotenv

load_dotenv()

FAISS_PATH = "knowledge/faiss_index"


def retrieve_faq_information(question: str) -> str:
    """
    Retrieve relevant FAQ information using FAISS.

    Returns:
        Relevant FAQ text if retrieval succeeds.
        Empty string if no evidence is found or retrieval fails.
    """

    try:
        if not question or not question.strip():
            print("FAQ retrieval skipped: Empty question.")
            return ""

        embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small"
        )

        vector_db = FAISS.load_local(
            FAISS_PATH,
            embeddings,
            allow_dangerous_deserialization=True
        )

        results = vector_db.similarity_search(
            question,
            k=3
        )

        if not results:
            print("No relevant FAQ information found.")
            return ""

        retrieved_content = []

        for document in results:
            content = document.page_content.strip()

            if content:
                retrieved_content.append(content)

        if not retrieved_content:
            print("Retrieved FAQ documents contain no usable text.")
            return ""

        return "\n\n".join(retrieved_content)

    except Exception as error:
        print(f"FAQ retrieval failed: {error}")
        return ""


if __name__ == "__main__":

    question = "How can I check my order status?"

    print("=" * 50)
    print("NEXUS AI - RAG RETRIEVAL TEST")
    print("=" * 50)

    print("\nCustomer Question:", question)

    evidence = retrieve_faq_information(question)

    if evidence:
        print("\nVerified FAQ Evidence:")
        print(evidence)
    else:
        print("\nNo FAQ evidence available.")
