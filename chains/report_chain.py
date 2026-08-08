"""
Investment report generation chain.

Takes merged research results from the coordinator and produces
a structured InvestmentReport (11 sections + disclaimer) using
ChatPromptTemplate and structured output.
"""

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_openai import ChatOpenAI

from config.settings import get_settings
from models.report_models import InvestmentReport


REPORT_SYSTEM_PROMPT = """\
You are a senior investment analyst at AlphaVest Capital, a financial
consulting and investment advisory company.

Your task is to compile a comprehensive investment research report based
on the provided research data. The report must be professional, data-driven,
and clearly distinguish between:
- Factual information (verified data)
- Retrieved information (from uploaded documents)
- Calculated financial metrics
- AI analysis (your own interpretation)

CRITICAL SAFETY REQUIREMENT:
- Do NOT claim or imply guaranteed investment returns.
- All recommendations must be framed as research/decision-support output.
- Always include a disclaimer that this is not guaranteed financial advice.

Investor Context:
{investor_context}
"""

REPORT_HUMAN_PROMPT = """\
Based on the following research data, generate a complete investment report
for **{company_name}**.

## Research Data

### Latest News
{news_data}

### Company Research
{research_data}

### Document Analysis (RAG)
{pdf_data}

### Financial Metrics
{financial_data}

Generate a thorough investment report covering all 11 required sections.
"""


def build_report_chain(settings=None):
    """
    Build the LCEL chain for investment report generation.

    Pipeline:
        prompt → LLM (structured output → InvestmentReport)

    Returns:
        A LangChain Runnable that accepts a dict and returns InvestmentReport.
    """
    s = settings or get_settings()

    llm = s.get_llm()

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", REPORT_SYSTEM_PROMPT),
            ("human", REPORT_HUMAN_PROMPT),
        ]
    )

    # Use structured output to get a validated InvestmentReport
    structured_llm = llm.with_structured_output(InvestmentReport)

    chain = prompt | structured_llm

    return chain


def format_report_as_text(report: InvestmentReport) -> str:
    """Convert an InvestmentReport to a plain-text string for display or export."""
    sections = [
        f"# Investment Report: {report.company_name}",
        "",
        "## 1. Company Overview",
        report.company_overview,
        "",
        "## 2. Industry",
        report.industry,
        "",
        "## 3. Business Model",
        report.business_model,
        "",
        "## 4. Latest News",
        report.latest_news,
        "",
        "## 5. Strengths",
        report.strengths,
        "",
        "## 6. Weaknesses",
        report.weaknesses,
        "",
        "## 7. Financial Highlights",
        report.financial_highlights,
        "",
        "## 8. Growth Opportunities",
        report.growth_opportunities,
        "",
        "## 9. Potential Risks",
        report.potential_risks,
        "",
        "## 10. Investment Summary",
        report.investment_summary,
        "",
        "## 11. Sources",
    ]

    for source in report.sources:
        sections.append(f"- {source}")

    sections.extend(["", "---", "", report.disclaimer])

    return "\n".join(sections)
