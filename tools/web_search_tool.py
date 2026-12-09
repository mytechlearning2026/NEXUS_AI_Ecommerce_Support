import os
import requests
from crewai.tools import tool
from dotenv import load_dotenv

load_dotenv()


@tool("Web Search Tool")
def web_search_tool(search_query: str) -> str:
    """
    Search public information using the Serper API.
    """

    api_key = os.getenv("SERPER_API_KEY")

    if not api_key:
        return "Serper API key is not configured."

    url = "https://google.serper.dev/search"

    headers = {
        "X-API-KEY": api_key,
        "Content-Type": "application/json"
    }

    payload = {
        "q": search_query
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=20
        )

        response.raise_for_status()

        data = response.json()

        results = data.get("organic", [])

        if not results:
            return "No web search results found."

        output = []

        for item in results[:5]:
            output.append(
                f"Title: {item.get('title')}\n"
                f"Link: {item.get('link')}\n"
                f"Snippet: {item.get('snippet')}"
            )

        return "\n\n".join(output)

    except requests.RequestException as error:
        return f"Web search failed: {error}"