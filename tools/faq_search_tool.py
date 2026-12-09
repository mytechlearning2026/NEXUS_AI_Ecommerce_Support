from crewai.tools import tool


@tool("FAQ Search Tool")
def faq_search_tool(search_query: str) -> str:
    """
    Search the company FAQ document for relevant information.
    """

    file_path = "knowledge/company_faq.txt"

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            faq_content = file.read()

        query_words = search_query.lower().split()

        matching_lines = []

        for line in faq_content.splitlines():
            if any(word in line.lower() for word in query_words):
                matching_lines.append(line)

        if not matching_lines:
            return "No relevant FAQ information found."

        return "\n".join(matching_lines)

    except FileNotFoundError:
        return "FAQ document not found."