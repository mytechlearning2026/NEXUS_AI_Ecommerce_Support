from crewai import Agent

from tools.faq_search_tool import faq_search_tool
from tools.rag_search_tool import rag_search_tool
from tools.support_escalation_tool import support_escalation_tool
from tools.ticket_lookup_tool import ticket_lookup_tool


def create_support_agent(llm):
    support_agent = Agent(
        role="Customer Support Agent",
        goal=(
            "Resolve customer questions using company knowledge, "
            "record complaints and retrieve support tickets."
        ),
        backstory=(
            "You are the Customer Support Specialist of NEXUS AI. "
            "You help customers with order enquiries, product "
            "questions, payment issues and complaints. "
            "Use the FAISS RAG Search Tool for company FAQ information. "
            "Use the FAQ Search Tool when keyword-based lookup is useful. "
            "Create support tickets for unresolved issues and retrieve "
            "existing tickets using their Ticket ID. "
            "Never invent company policies or promise refunds."
        ),
        tools=[
            rag_search_tool,
            faq_search_tool,
            support_escalation_tool,
            ticket_lookup_tool
        ],
        llm=llm,
        verbose=True
    )

    return support_agent