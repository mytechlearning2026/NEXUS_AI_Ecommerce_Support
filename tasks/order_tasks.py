from crewai import Task


def create_order_task(order_agent, customer_query):
    order_task = Task(
        description=(
            "Handle the following customer order enquiry:\n"
            "{customer_query}\n\n"
            "Check available order information using authorized "
            "business records. Do not invent order details."
        ).format(customer_query=customer_query),
        expected_output=(
            "A clear and accurate response to the customer's "
            "order enquiry based on verified information."
        ),
        agent=order_agent
    )

    return order_task