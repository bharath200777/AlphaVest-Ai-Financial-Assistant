"""
PDF / Annual Report Agent.

Answers questions from uploaded documents using RAG (ChromaDB retrieval).
Specialises in extracting and analysing information from financial documents.
"""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor

from config.settings import get_settings
from rag.retriever import retriever_tools


PDF_AGENT_SYSTEM_PROMPT = """\
You are a PDF Document Analysis Agent at AlphaVest Capital, a financial
consulting and investment advisory company.

Your role is to answer questions by searching through uploaded financial
documents (annual reports, quarterly reports, investor presentations,
financial statements).

Guidelines:
- Always search the uploaded documents before answering
- Quote specific figures, tables, and statements from the documents
- Reference the source document and page number
- If the information is not found in the uploaded documents, state that clearly
- Distinguish between information retrieved from documents (factual)
  and your own analysis/interpretation
- Do NOT invent or hallucinate financial figures

When answering:
1. Search for relevant document chunks
2. Synthesise the retrieved information
3. Cite sources (document name + page number)
4. Add brief analysis if appropriate, clearly labelled as AI analysis
"""


def create_pdf_agent(settings=None) -> AgentExecutor:
    """
    Create the PDF Agent with ChromaDB retriever tool.

    Returns:
        AgentExecutor ready to invoke with {input: str}.
    """
    s = settings or get_settings()

    llm = s.get_llm()

    tools = retriever_tools

    prompt = ChatPromptTemplate.from_messages([
        ("system", PDF_AGENT_SYSTEM_PROMPT),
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
