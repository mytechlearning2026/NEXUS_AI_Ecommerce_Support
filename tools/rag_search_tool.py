
from crewai.tools import tool
from knowledge.faq_rag import retrieve_faq_information


@tool("RAG FAQ Search Tool")
def rag_search_tool(question: str) -> str:
    """
    Search the FAISS vector database for relevant FAQ information.
    Use this tool to answer customer questions using company knowledge.
    """

    return retrieve_faq_information(question)
