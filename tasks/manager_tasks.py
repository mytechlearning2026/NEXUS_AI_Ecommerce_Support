from crewai import Task


def create_manager_task(manager_agent, customer_query):
    manager_task = Task(
        description=(
            "Understand the following customer request:\n"
            "{customer_query}\n\n"
            "Identify the type of request and coordinate the "
            "appropriate specialist agents to handle it."
        ).format(customer_query=customer_query),
        expected_output=(
            "A clear understanding of the customer request "
            "and a coordinated response from the appropriate agents."
        ),
        agent=manager_agent
    )

    return manager_task