"""
Wikipedia lookup tool for company and industry background research.
"""

from langchain_core.tools import tool


@tool
def wikipedia_lookup(topic: str) -> str:
    """
    Look up a topic on Wikipedia and return a summary.

    Useful for getting background information on companies, industries,
    financial concepts, and notable business figures.

    Args:
        topic: The topic to search for, e.g. 'Apple Inc.' or 'CAGR finance'
    """
    try:
        import wikipedia

        # Search for matching pages
        search_results = wikipedia.search(topic, results=3)

        if not search_results:
            return f"No Wikipedia articles found for '{topic}'."

        # Try to get the summary of the best match
        try:
            page = wikipedia.page(search_results[0], auto_suggest=False)
            summary = wikipedia.summary(
                search_results[0], sentences=5, auto_suggest=False
            )
            return (
                f"**{page.title}**\n\n"
                f"{summary}\n\n"
                f"Source: {page.url}"
            )
        except wikipedia.DisambiguationError as e:
            # If disambiguation, try the first option
            try:
                first_option = e.options[0]
                summary = wikipedia.summary(first_option, sentences=5)
                return (
                    f"**{first_option}**\n\n"
                    f"{summary}\n\n"
                    f"(Disambiguation: multiple matches found)"
                )
            except Exception:
                return f"Multiple Wikipedia matches found for '{topic}': {', '.join(e.options[:5])}"

        except wikipedia.PageError:
            return f"No exact Wikipedia page found for '{topic}'."

    except Exception as e:
        return f"Wikipedia lookup error: {str(e)}"


# Export list for agent tool registration
wiki_tools = [wikipedia_lookup]
