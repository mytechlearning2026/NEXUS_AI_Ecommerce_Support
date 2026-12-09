
from crewai import Task


def create_customer_request_task(customer_query):

    customer_task = Task(
        description=(
            "Handle the following customer request for NEXUS AI:\n\n"
            f"Customer Request: {customer_query}\n\n"

            "Understand the customer's intent and delegate the "
            "work to the appropriate specialist agents.\n\n"

            "Use the Order Agent for order and cart enquiries.\n"
            "Use the Support Agent for complaints and support tickets.\n"
            "Use the Knowledge Agent for FAQ and product information.\n"
            "Use the Research Agent when external web research is required.\n"
            "Use the Quality Assurance Agent to review the response.\n\n"

            "Use verified business records and retrieved information. "
            "Never invent order details, product prices, stock quantities "
            "or company policies."
        ),

        expected_output=(
            "A clear, accurate and customer-friendly response "
            "based on verified information, including relevant "
            "order details or support ticket information when applicable."
        )
    )

    return customer_task
