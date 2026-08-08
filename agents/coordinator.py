"""
Financial Research Coordinator — the main orchestrator agent.

Classifies user intent using RunnableBranch, delegates to sub-agents,
merges results using RunnableParallel, and generates structured reports.
"""

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnableParallel, RunnableBranch
from langchain_core.output_parsers import StrOutputParser

from config.settings import get_settings
from agents.news_agent import create_news_agent
from agents.research_agent import create_research_agent
from agents.pdf_agent import create_pdf_agent
from agents.email_agent import create_email_agent
from chains.report_chain import build_report_chain, format_report_as_text
from chains.comparison_chain import build_comparison_chain
from chains.summary_chain import summarize_report
from memory.investor_profile import InvestorProfileStore


# ── Intent Classification ───────────────────────────────────────────────

INTENT_SYSTEM_PROMPT = """\
You are an intent classifier for a financial research assistant.
Classify the user's query into exactly ONE of the following categories:

- "news": User wants latest financial news, market updates, or headlines
- "research": User wants deep company research, analysis, or overview
- "pdf_qa": User wants to ask questions about uploaded documents/reports
- "comparison": User wants to compare multiple companies
- "report": User wants a full investment research report generated
- "email": User wants to send a report or information via email
- "calculation": User wants financial calculations (CAGR, ROI, growth)
- "general": General conversation, greetings, or unclear intent

Respond with ONLY the category name, nothing else.
"""


def _build_intent_classifier(settings=None):
    """Build a chain that classifies user intent into a category string."""
    s = settings or get_settings()
    llm = s.get_llm(temperature=0)
    prompt = ChatPromptTemplate.from_messages([
        ("system", INTENT_SYSTEM_PROMPT),
        ("human", "{input}"),
    ])
    return prompt | llm | StrOutputParser() | RunnableLambda(lambda x: x.strip().lower())


# ── Coordinator ─────────────────────────────────────────────────────────


class FinancialCoordinator:
    """
    Main orchestrator that:
    1. Classifies user intent
    2. Routes to appropriate sub-agent(s)
    3. Merges results and generates reports when needed
    4. Manages investor profile context
    """

    def __init__(self, investor_name: str = "default", settings=None):
        self.settings = settings or get_settings()
        self.investor_name = investor_name

        # Sub-agents (lazy init)
        self._news_agent = None
        self._research_agent = None
        self._pdf_agent = None
        self._email_agent = None

        # Chains
        self._report_chain = None
        self._comparison_chain = None
        self._intent_classifier = _build_intent_classifier(self.settings)

        # Memory
        self._profile_store = InvestorProfileStore(settings=self.settings)

    # -- Lazy agent initialisation ------------------------------------

    @property
    def news_agent(self):
        if self._news_agent is None:
            self._news_agent = create_news_agent(self.settings)
        return self._news_agent

    @property
    def research_agent(self):
        if self._research_agent is None:
            self._research_agent = create_research_agent(self.settings)
        return self._research_agent

    @property
    def pdf_agent(self):
        if self._pdf_agent is None:
            self._pdf_agent = create_pdf_agent(self.settings)
        return self._pdf_agent

    @property
    def email_agent(self):
        if self._email_agent is None:
            self._email_agent = create_email_agent(self.settings)
        return self._email_agent

    @property
    def report_chain(self):
        if self._report_chain is None:
            self._report_chain = build_report_chain(self.settings)
        return self._report_chain

    @property
    def comparison_chain(self):
        if self._comparison_chain is None:
            self._comparison_chain = build_comparison_chain(self.settings)
        return self._comparison_chain

    # -- Intent classification ----------------------------------------

    def classify_intent(self, user_input: str) -> str:
        """Classify user input into an intent category."""
        try:
            intent = self._intent_classifier.invoke({"input": user_input})
            valid_intents = [
                "news", "research", "pdf_qa", "comparison",
                "report", "email", "calculation", "general",
            ]
            return intent if intent in valid_intents else "general"
        except Exception:
            return "general"

    # -- Agent invocation helpers -------------------------------------

    def _invoke_agent(self, agent, query: str) -> str:
        """Invoke an agent and extract the output string."""
        try:
            result = agent.invoke({"input": query})
            return result.get("output", str(result))
        except Exception as e:
            return f"Agent error: {str(e)}"

    # -- Main entry point ---------------------------------------------

    def process_query(self, user_input: str) -> dict:
        """
        Process a user query end-to-end.

        Returns a dict with:
            - intent: classified intent
            - response: main text response
            - news: news data (if applicable)
            - research: research data (if applicable)
            - pdf_chunks: retrieved chunks (if applicable)
            - report: InvestmentReport (if applicable)
            - comparison: ComparisonTable (if applicable)
            - sources: list of sources
        """
        intent = self.classify_intent(user_input)

        result = {
            "intent": intent,
            "response": "",
            "news": "",
            "research": "",
            "pdf_chunks": "",
            "report": None,
            "comparison": None,
            "sources": [],
        }

        try:
            if intent == "news":
                result["news"] = self._invoke_agent(self.news_agent, user_input)
                result["response"] = result["news"]

            elif intent == "research":
                result["research"] = self._invoke_agent(
                    self.research_agent, user_input
                )
                result["response"] = result["research"]

                # Track researched company
                self._track_company(user_input)

            elif intent == "pdf_qa":
                result["pdf_chunks"] = self._invoke_agent(
                    self.pdf_agent, user_input
                )
                result["response"] = result["pdf_chunks"]

            elif intent == "comparison":
                # Fan out to research agent for each company mentioned
                result["research"] = self._invoke_agent(
                    self.research_agent, user_input
                )
                try:
                    comparison = self.comparison_chain.invoke(
                        {"companies_data": result["research"]}
                    )
                    result["comparison"] = comparison
                    result["response"] = (
                        f"## Comparison Results\n\n{result['research']}"
                    )
                except Exception as e:
                    result["response"] = result["research"]

            elif intent == "report":
                result = self._generate_full_report(user_input, result)

            elif intent == "email":
                result["response"] = self._invoke_agent(
                    self.email_agent, user_input
                )

            elif intent == "calculation":
                result["research"] = self._invoke_agent(
                    self.research_agent, user_input
                )
                result["response"] = result["research"]

            else:  # general
                result["response"] = self._handle_general(user_input)

        except Exception as e:
            result["response"] = f"I encountered an error: {str(e)}"

        return result

    # -- Full Report Pipeline (RunnableParallel) ----------------------

    def _generate_full_report(self, user_input: str, result: dict) -> dict:
        """
        Generate a full investment report by running sub-agents in parallel
        and feeding results into the report chain.
        """
        # Fan out to multiple agents using RunnableParallel
        parallel = RunnableParallel(
            news=RunnableLambda(
                lambda x: self._invoke_agent(self.news_agent, x["input"])
            ),
            research=RunnableLambda(
                lambda x: self._invoke_agent(self.research_agent, x["input"])
            ),
            pdf_context=RunnableLambda(
                lambda x: self._invoke_agent(self.pdf_agent, x["input"])
            ),
        )

        # Execute parallel research
        parallel_results = parallel.invoke({"input": user_input})

        result["news"] = parallel_results["news"]
        result["research"] = parallel_results["research"]
        result["pdf_chunks"] = parallel_results["pdf_context"]

        # Get investor context
        investor_context = self._profile_store.get_profile_context(
            self.investor_name
        )

        # Extract company name from the query (best effort)
        company_name = self._extract_company_name(user_input)

        # Generate structured report
        try:
            report = self.report_chain.invoke({
                "company_name": company_name,
                "news_data": result["news"],
                "research_data": result["research"],
                "pdf_data": result["pdf_chunks"],
                "financial_data": "",
                "investor_context": investor_context,
            })
            result["report"] = report
            result["response"] = format_report_as_text(report)
        except Exception as e:
            result["response"] = (
                f"## Research Results\n\n"
                f"### News\n{result['news']}\n\n"
                f"### Research\n{result['research']}\n\n"
                f"### Document Analysis\n{result['pdf_chunks']}\n\n"
                f"*(Report formatting failed: {str(e)})*"
            )

        # Track company
        self._track_company(user_input)

        return result

    # -- General conversation handler ---------------------------------

    def _handle_general(self, user_input: str) -> str:
        """Handle general/conversational queries."""
        s = self.settings
        llm = s.get_llm(temperature=0.3)

        investor_context = self._profile_store.get_profile_context(
            self.investor_name
        )

        prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                "You are a helpful financial research assistant at AlphaVest Capital. "
                "You help investors with financial research, company analysis, and "
                "investment decisions. Be professional and helpful.\n\n"
                f"Investor Context:\n{investor_context}",
            ),
            ("human", "{input}"),
        ])

        chain = prompt | llm | StrOutputParser()
        return chain.invoke({"input": user_input})

    # -- Helpers -------------------------------------------------------

    def _extract_company_name(self, query: str) -> str:
        """Best-effort extraction of company name from query."""
        s = self.settings
        llm = s.get_llm(temperature=0)
        prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                "Extract the main company name from the user's query. "
                "Respond with ONLY the company name. If no company is mentioned, "
                "respond with 'General Research'.",
            ),
            ("human", "{input}"),
        ])
        chain = prompt | llm | StrOutputParser()
        try:
            return chain.invoke({"input": query}).strip()
        except Exception:
            return "General Research"

    def _track_company(self, query: str) -> None:
        """Track a researched company in the investor profile."""
        try:
            company = self._extract_company_name(query)
            if company and company != "General Research":
                self._profile_store.update_researched_companies(
                    self.investor_name, company
                )
        except Exception:
            pass  # Non-critical; don't break the flow
