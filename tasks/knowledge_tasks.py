from crewai import Task


def create_knowledge_task(knowledge_agent, customer_query):
    knowledge_task = Task(
        description=(
            "Find information relevant to this customer question:\n"
            "{customer_query}\n\n"
            "Use the approved company knowledge base. "
            "Provide only information supported by retrieved documents. "
            "If no relevant information is found, clearly say so."
        ).format(customer_query=customer_query),
        expected_output=(
            "Relevant information from company documents, "
            "with a clear answer or an indication that information "
            "was not found."
        ),
        agent=knowledge_agent
    )

    return knowledge_task