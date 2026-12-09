
from crewai import Agent
from tools.web_search_tool import web_search_tool

def create_research_agent(llm):
    research_agent = Agent(
        role="Research Agent",
        goal=(
            "Find relevant and reliable information "
            "from public websites using Serper web search."
        ),
        backstory=(
            "You are the research specialist of NEXUS AI. "
            "You use Serper web search to research external "
            "information. You provide relevant findings and "
            "source links. Never present unverified web information "
            "as official company policy or order information."
        ),
        tools=[web_search_tool],
        llm=llm,
        verbose=True
    )

    return research_agent
