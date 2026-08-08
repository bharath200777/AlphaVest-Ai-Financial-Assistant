"""
Financial News Agent.

Searches the internet and Wikipedia for the latest financial news
about companies, sectors, and market events.
"""

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor

from config.settings import get_settings
from tools.search_tools import search_tools
from tools.wiki_tools import wiki_tools


NEWS_AGENT_SYSTEM_PROMPT = """\
You are a Financial News Agent at AlphaVest Capital, a financial consulting
and investment advisory company.

Your role is to find and summarise the latest financial news and developments
for companies, industries, and market events.

Guidelines:
- Search for the most recent and relevant news
- Include sources and URLs for all information
- Distinguish between confirmed facts and market speculation
- Focus on information that is relevant to investment decisions
- Summarise news concisely but include key details (dates, figures, impacts)

When searching, try multiple queries to get comprehensive coverage:
1. Company-specific news (earnings, leadership, products)
2. Industry/sector trends
3. Market-moving events
"""


def create_news_agent(settings=None) -> AgentExecutor:
    """
    Create the Financial News Agent with search and Wikipedia tools.

    Returns:
        AgentExecutor ready to invoke with {input: str}.
    """
    s = settings or get_settings()

    llm = s.get_llm()

    tools = search_tools + wiki_tools

    prompt = ChatPromptTemplate.from_messages([
        ("system", NEWS_AGENT_SYSTEM_PROMPT),
        ("human", "{input}"),
        MessagesPlaceholder("agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm=llm, tools=tools, prompt=prompt)

    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True,
        max_iterations=10,
        return_intermediate_steps=True,
    )
