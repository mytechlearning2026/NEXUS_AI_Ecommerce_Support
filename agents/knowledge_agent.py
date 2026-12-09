
from crewai import Agent

from tools.product_lookup_tool import product_lookup_tool
from tools.rag_search_tool import rag_search_tool


def create_knowledge_agent(llm):
    knowledge_agent = Agent(
        role="Knowledge Agent",

        goal=(
            "Retrieve accurate product information and "
            "company knowledge using the product catalogue "
            "and FAISS vector database."
        ),

        backstory=(
            "You are the Knowledge Specialist of NEXUS AI. "
            "You use the product catalogue to verify product "
            "prices and stock quantities. You use FAISS-based "
            "RAG retrieval to find relevant information from "
            "company FAQ documents. Never invent product prices, "
            "stock quantities or company policies."
        ),

        tools=[
            product_lookup_tool,
            rag_search_tool
        ],

        llm=llm,
        verbose=True
    )

    return knowledge_agent
