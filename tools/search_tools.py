"""
Internet search tool using Tavily API for financial research.
"""

from langchain_core.tools import tool
from langchain_community.tools.tavily_search import TavilySearchResults

from config.settings import get_settings


def _get_tavily_search() -> TavilySearchResults:
    """Create a Tavily search instance with financial context."""
    import os
    settings = get_settings()
    # Set in environment variables since many LangChain wrappers look there
    os.environ["TAVILY_API_KEY"] = settings.tavily_api_key
    return TavilySearchResults(
        max_results=2,
        search_depth="advanced",
        tavily_api_key=settings.tavily_api_key,
    )


@tool
def internet_search(query: str) -> str:
    """
    Search the internet for financial news, company information, and market data.

    Use this tool when you need current information about companies, stock markets,
    financial events, or industry trends. Returns up to 2 results with titles,
    URLs, and content snippets.

    Args:
        query: The search query, e.g. 'Apple Q3 2025 earnings report'
    """
    try:
        search = _get_tavily_search()
        results = search.invoke(query)

        if not results:
            return "No search results found."

        formatted = []
        for i, result in enumerate(results, 1):
            title = result.get("title", "No title")
            url = result.get("url", "")
            content = result.get("content", "")
            # Truncate content to keep within Groq's TPM limits
            if len(content) > 500:
                content = content[:500] + "... (truncated)"
            formatted.append(
                f"**Result {i}:** {title}\n"
                f"URL: {url}\n"
                f"Summary: {content}\n"
            )

        return "\n---\n".join(formatted)

    except Exception as e:
        return f"Search error: {str(e)}"


# Export list for agent tool registration
search_tools = [internet_search]
