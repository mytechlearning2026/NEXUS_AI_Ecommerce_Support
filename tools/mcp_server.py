
import sys
from pathlib import Path

import pandas as pd
from mcp.server.fastmcp import FastMCP


# =====================================================
# PROJECT CONFIGURATION
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PRODUCT_FILE = PROJECT_ROOT / "data" / "products.xlsx"
ORDER_FILE = PROJECT_ROOT / "data" / "orders.xlsx"


# =====================================================
# CREATE MCP SERVER
# =====================================================

mcp = FastMCP("NEXUS AI Ecommerce MCP Server")


# =====================================================
# MCP TOOL 1: PRODUCT SEARCH
# =====================================================

@mcp.tool()
def search_products(product_name: str) -> str:
    """
    Search the NEXUS AI product catalogue.

    Returns verified product name, price and available stock.
    """

    if not product_name or not product_name.strip():
        return "Please provide a product name."

    try:
        if not PRODUCT_FILE.exists():
            return "Product catalogue file was not found."

        df = pd.read_excel(PRODUCT_FILE)

        required_columns = [
            "product_name",
            "price",
            "stock_quantity"
        ]

        if not all(column in df.columns for column in required_columns):
            return "Product catalogue is missing required columns."

        search_text = product_name.strip().lower()

        matches = df[
            df["product_name"]
            .astype(str)
            .str.lower()
            .str.contains(search_text, regex=False)
        ]

        if matches.empty:
            return f"No products found for: {product_name}"

        results = ["NEXUS AI Product Search Results:"]

        for _, product in matches.iterrows():
            results.append(
                f"Product: {product['product_name']}\n"
                f"Price: Rs. {float(product['price']):.2f}\n"
                f"Available Stock: {int(product['stock_quantity'])}"
            )

        return "\n\n".join(results)

    except Exception as error:
        return f"Product search failed: {str(error)}"


# =====================================================
# MCP TOOL 2: ORDER STATUS
# =====================================================

@mcp.tool()
def get_order_status(order_id: str) -> str:
    """
    Retrieve verified order details using an order ID.
    """

    if not order_id or not order_id.strip():
        return "Please provide an order ID."

    try:
        if not ORDER_FILE.exists():
            return "Order records file was not found."

        df = pd.read_excel(ORDER_FILE)

        required_columns = [
            "order_id",
            "customer_name",
            "product_name",
            "quantity",
            "order_status"
        ]

        if not all(column in df.columns for column in required_columns):
            return "Order records are missing required columns."

        search_id = order_id.strip().upper()

        matches = df[
            df["order_id"]
            .astype(str)
            .str.upper()
            == search_id
        ]

        if matches.empty:
            return f"No order found for ID: {search_id}"

        order = matches.iloc[0]

        return (
            "NEXUS AI Verified Order Details:\n\n"
            f"Order ID: {order['order_id']}\n"
            f"Customer: {order['customer_name']}\n"
            f"Product: {order['product_name']}\n"
            f"Quantity: {order['quantity']}\n"
            f"Order Status: {order['order_status']}"
        )

    except Exception as error:
        return f"Order lookup failed: {str(error)}"


# =====================================================
# START MCP SERVER
# =====================================================

if __name__ == "__main__":
    mcp.run(transport="stdio")
