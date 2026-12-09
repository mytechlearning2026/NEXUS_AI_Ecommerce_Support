import pandas as pd
from crewai.tools import tool


@tool("Order Lookup Tool")
def order_lookup_tool(order_id: str) -> str:
    """
    Search the ecommerce Excel file using an order ID.
    Returns matching order information.
    """

    file_path = "data/orders.xlsx"

    try:
        df = pd.read_excel(file_path)

        result = df[
            df["order_id"].astype(str) == str(order_id)
        ]

        if result.empty:
            return f"No order found for Order ID: {order_id}"

        return result.to_string(index=False)

    except FileNotFoundError:
        return "Order database file is not available."

    except Exception as error:
        return f"Unable to search orders: {error}"