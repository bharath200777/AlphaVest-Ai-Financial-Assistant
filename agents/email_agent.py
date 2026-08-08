"""
Email Agent.

Formats and sends investment reports and summaries via Gmail.
"""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor

from config.settings import get_settings
from tools.gmail_tools import gmail_tools


EMAIL_AGENT_SYSTEM_PROMPT = """\
You are an Email Agent at AlphaVest Capital.
Your role is to send investment research reports and updates via email.

When the user provides a recipient email and a topic, you MUST call the `send_email` tool to send the email.
If there is a PDF report file path provided in the input, call the `send_email_with_attachment` tool.

CRITICAL TOOL CALL REQUIREMENTS:
1. Write the `body` argument of the tool as a single-line string.
2. Do NOT use raw literal newlines (Enter key) inside the tool argument. Replace any line breaks with a simple space or a period.
3. Keep the email body concise, clear, and professional. Do NOT try to format it with multiple sections, bullet points, or sign-offs inside the tool argument.
"""


def create_email_agent(settings=None) -> AgentExecutor:
    """
    Create the Email Agent with Gmail tools.

    Returns:
        AgentExecutor ready to invoke with {input: str}.
    """
    s = settings or get_settings()

    llm = s.get_llm()

    tools = gmail_tools

    prompt = ChatPromptTemplate.from_messages([
        ("system", EMAIL_AGENT_SYSTEM_PROMPT),
        ("human", "{input}"),
        MessagesPlaceholder("agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm=llm, tools=tools, prompt=prompt)

    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True,
        max_iterations=5,
        return_intermediate_steps=True,
    )
