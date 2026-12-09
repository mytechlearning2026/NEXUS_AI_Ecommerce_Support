
import pandas as pd
from crewai.tools import tool

@tool("Product Lookup Tool")
def product_lookup_tool(product_name: str) -> str:
    """
    Search the product catalogue using a product name.
    Returns product price and stock quantity.
    """
    file_path = "data/products.xlsx"

    try:
        df = pd.read_excel(file_path)

        result = df[
            df["product_name"].str.contains(
                product_name,
                case=False,
                na=False
            )
        ]

        if result.empty:
            return f"Product not found: {product_name}"

        return result.to_string(index=False)

    except FileNotFoundError:
        return "Product catalogue file is not available."

    except Exception as error:
        return f"Unable to search products: {error}"
