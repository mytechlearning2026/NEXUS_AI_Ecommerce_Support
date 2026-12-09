
import pandas as pd
from crewai.tools import tool


@tool("Ticket Lookup Tool")
def ticket_lookup_tool(ticket_id: str) -> str:
    """
    Search the support ticket database using a ticket ID.
    """

    file_path = "data/support_tickets.csv"

    try:
        df = pd.read_csv(file_path)

        result = df[
            df["ticket_id"].astype(str).str.upper()
            == ticket_id.strip().upper()
        ]

        if result.empty:
            return f"No support ticket found: {ticket_id}"

        return result.to_string(index=False)

    except FileNotFoundError:
        return "Support ticket database is not available."

    except Exception as error:
        return f"Unable to search support tickets: {error}"
