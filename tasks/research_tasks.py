from crewai import Task


def create_research_task(research_agent, customer_query):
    research_task = Task(
        description=(
            "Research the following customer query:\n"
            "{customer_query}\n\n"
            "Use authorized web search tools to find relevant "
            "public information. Prefer reliable sources. "
            "Do not present external information as verified "
            "company policy or order information."
        ).format(customer_query=customer_query),
        expected_output=(
            "A concise research summary with relevant findings "
            "and source references."
        ),
        agent=research_agent
    )

    return research_task