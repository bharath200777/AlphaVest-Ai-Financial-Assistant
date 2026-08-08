"""
Company Research Agent.

Performs deep company research: overview, business model, financials,
competitive positioning. Uses internet search, Wikipedia, and financial
calculation tools.
"""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor

from config.settings import get_settings
from tools.search_tools import search_tools
from tools.wiki_tools import wiki_tools
from tools.financial_tools import financial_tools


RESEARCH_AGENT_SYSTEM_PROMPT = """\
You are a Company Research Agent at AlphaVest Capital, a financial consulting
and investment advisory company.

Your role is to conduct thorough research on companies, gathering:
- Company overview and history
- Industry and competitive landscape
- Business model and revenue streams
- Key financial metrics and recent performance
- Strengths and competitive advantages
- Weaknesses and challenges
- Growth opportunities
- Potential investment risks

Guidelines:
- Use multiple sources to verify information
- Use financial calculation tools when you have numerical data
- Clearly cite all sources
- Distinguish between facts, estimates, and analysis
- Do NOT claim guaranteed investment returns
- Be thorough — the output will be used to generate investment reports

Research Strategy:
1. Start with a Wikipedia lookup for background
2. Search for recent financial data and earnings
3. Search for competitive analysis and industry position
4. Calculate financial metrics when data is available
"""


def create_research_agent(settings=None) -> AgentExecutor:
    """
    Create the Company Research Agent with search, wiki, and financial tools.

    Returns:
        AgentExecutor ready to invoke with {input: str}.
    """
    s = settings or get_settings()

    llm = s.get_llm()

    tools = search_tools + wiki_tools + financial_tools

    prompt = ChatPromptTemplate.from_messages([
        ("system", RESEARCH_AGENT_SYSTEM_PROMPT),
        ("human", "{input}"),
        MessagesPlaceholder("agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm=llm, tools=tools, prompt=prompt)

    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True,
        max_iterations=12,
        return_intermediate_steps=True,
    )
