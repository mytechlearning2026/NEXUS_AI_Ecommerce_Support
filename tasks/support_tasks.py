from crewai import Task


def create_support_task(support_agent, customer_query):
    support_task = Task(
        description=(
            "Handle the following customer support request:\n"
            "{customer_query}\n\n"
            "Provide a polite and professional response. "
            "Use approved company FAQs and policies. "
            "If the information is unavailable, do not guess. "
            "Recommend escalation when necessary."
        ).format(customer_query=customer_query),
        expected_output=(
            "A helpful, accurate, and customer-friendly "
            "response to the support request."
        ),
        agent=support_agent
    )

    return support_task