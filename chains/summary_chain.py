"""
Executive summary chain.

Produces a concise ExecutiveSummary from an InvestmentReport,
suitable for email delivery or quick review.
"""

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_openai import ChatOpenAI

from config.settings import get_settings
from models.report_models import ExecutiveSummary, InvestmentReport
from chains.report_chain import format_report_as_text


SUMMARY_SYSTEM_PROMPT = """\
You are a senior investment analyst at AlphaVest Capital.
Distill the provided investment report into a brief executive summary.

The summary must include:
- A one-sentence headline thesis
- 3-5 key bullet points
- A clear recommendation (Buy / Hold / Sell / Further Research Needed)
- A risk level assessment (low / moderate / high)

IMPORTANT: State clearly that this is AI-generated research, not financial advice.
"""

SUMMARY_HUMAN_PROMPT = """\
Create an executive summary from the following investment report:

{report_text}
"""


def build_summary_chain(settings=None):
    """
    Build the LCEL chain for executive summary generation.

    Returns:
        A Runnable that accepts {report_text: str} and returns ExecutiveSummary.
    """
    s = settings or get_settings()

    llm = s.get_llm()

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SUMMARY_SYSTEM_PROMPT),
            ("human", SUMMARY_HUMAN_PROMPT),
        ]
    )

    structured_llm = llm.with_structured_output(ExecutiveSummary)

    return prompt | structured_llm


def summarize_report(report: InvestmentReport, settings=None) -> ExecutiveSummary:
    """
    Convenience function: convert an InvestmentReport to an ExecutiveSummary.
    """
    chain = build_summary_chain(settings)
    report_text = format_report_as_text(report)
    return chain.invoke({"report_text": report_text})
