"""
Core Pydantic models for data flowing through the system.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ── User Input ──────────────────────────────────────────────────────────


class UserQuery(BaseModel):
    """Represents a parsed user query with classified intent."""

    raw_query: str = Field(..., description="Original user input")
    intent: str = Field(
        default="general",
        description="Classified intent: news | research | pdf_qa | comparison | report | email | general",
    )
    companies: list[str] = Field(
        default_factory=list,
        description="Company names extracted from the query",
    )
    timeframe: Optional[str] = Field(
        default=None,
        description="Time period mentioned (e.g. 'Q3 2025', 'last year')",
    )


# ── News ────────────────────────────────────────────────────────────────


class NewsItem(BaseModel):
    """A single news article or headline."""

    title: str
    source: str = ""
    url: str = ""
    snippet: str = ""
    published_date: Optional[str] = None


# ── Financial Metrics ───────────────────────────────────────────────────


class FinancialMetric(BaseModel):
    """A single calculated financial metric."""

    metric_name: str = Field(..., description="e.g. 'Revenue Growth', 'CAGR', 'ROI'")
    value: float
    formatted_value: str = Field(..., description="Human-readable string like '12.5%'")
    details: str = Field(default="", description="Calculation breakdown")


# ── Company Profile ─────────────────────────────────────────────────────


class CompanyProfile(BaseModel):
    """Summary profile for a company used throughout the system."""

    name: str
    industry: str = ""
    description: str = ""
    market_cap: Optional[str] = None
    headquarters: Optional[str] = None


# ── Agent Response ──────────────────────────────────────────────────────


class AgentResponse(BaseModel):
    """Standardised wrapper returned by every sub-agent."""

    agent_name: str
    status: str = Field(default="success", description="success | error")
    content: str = Field(default="", description="Main text response")
    news_items: list[NewsItem] = Field(default_factory=list)
    financial_metrics: list[FinancialMetric] = Field(default_factory=list)
    retrieved_chunks: list[str] = Field(
        default_factory=list,
        description="RAG chunks retrieved from uploaded documents",
    )
    sources: list[str] = Field(default_factory=list, description="URLs or doc references")
    error_message: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)


# ── Investor Profile ───────────────────────────────────────────────────


class InvestorProfile(BaseModel):
    """Long-term investor preferences stored in SQLite."""

    investor_name: str
    investment_interests: list[str] = Field(default_factory=list)
    preferred_industries: list[str] = Field(default_factory=list)
    risk_profile: str = Field(
        default="moderate",
        description="conservative | moderate | aggressive",
    )
    frequently_researched: list[str] = Field(
        default_factory=list,
        description="Company names the investor researches often",
    )
