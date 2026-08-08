"""
Multi-company comparison chain.

Takes information about multiple companies and generates a structured
ComparisonTable with side-by-side metrics and comparative analysis.
"""

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from config.settings import get_settings
from models.report_models import ComparisonTable


COMPARISON_SYSTEM_PROMPT = """\
You are a senior investment analyst at AlphaVest Capital.
Your task is to create a structured comparison of multiple companies based
on the provided research data.

Be factual and balanced. Clearly note where data is estimated vs. verified.
Do NOT claim guaranteed returns.
"""

COMPARISON_HUMAN_PROMPT = """\
Compare the following companies based on the research data provided:

{companies_data}

Generate a structured comparison covering:
- Key financial metrics for each company
- Strengths and risks for each
- A brief comparative summary
- An overall recommendation for each
"""


def build_comparison_chain(settings=None):
    """
    Build the LCEL chain for multi-company comparison.

    Returns:
        A Runnable that accepts {companies_data: str} and returns ComparisonTable.
    """
    s = settings or get_settings()

    llm = s.get_llm()

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", COMPARISON_SYSTEM_PROMPT),
            ("human", COMPARISON_HUMAN_PROMPT),
        ]
    )

    structured_llm = llm.with_structured_output(ComparisonTable)

    return prompt | structured_llm
