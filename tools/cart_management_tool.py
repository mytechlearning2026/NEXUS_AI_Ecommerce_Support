
import pandas as pd
from crewai.tools import tool

# Temporary cart storage for testing
shopping_cart = []


@tool("Cart Management Tool")
def cart_management_tool(
    action: str,
    product_name: str = "",
    quantity: int = 1
) -> str:
    """
    Add products, view cart contents or calculate cart total.
    Product prices are retrieved from the Excel catalogue.
    Actions: add, view, total
    """

    if action == "add":

        if not product_name.strip():
            return "Product name is required."

        if quantity <= 0:
            return "Quantity must be greater than zero."

        try:
            df = pd.read_excel("data/products.xlsx")

            result = df[
                df["product_name"].str.lower()
                == product_name.strip().lower()
            ]

            if result.empty:
                return f"Product not found: {product_name}"

            product = result.iloc[0]

            price = float(product["price"])
            stock = int(product["stock_quantity"])

            if quantity > stock:
                return (
                    f"Insufficient stock. Available quantity: {stock}"
                )

            shopping_cart.append({
                "product_name": product["product_name"],
                "quantity": quantity,
                "price": price
            })

            return (
                f"{quantity} x {product_name} added to cart. "
                f"Unit price: Rs. {price:.2f}"
            )

        except FileNotFoundError:
            return "Product catalogue file is not available."

        except Exception as error:
            return f"Unable to add product: {error}"

    elif action == "view":

        if not shopping_cart:
            return "Your shopping cart is empty."

        return str(shopping_cart)

    elif action == "total":

        total = sum(
            item["quantity"] * item["price"]
            for item in shopping_cart
        )

        return f"Cart total: Rs. {total:.2f}"

    return "Invalid action. Use add, view or total."
