"""
Tests for Pydantic models.
"""

import pytest
from pydantic import ValidationError

from models.schemas import (
    UserQuery,
    NewsItem,
    FinancialMetric,
    AgentResponse,
    InvestorProfile,
)
from models.report_models import (
    InvestmentReport,
    ComparisonTable,
    CompanyComparisonEntry,
    ExecutiveSummary,
    EmailPayload,
)


class TestUserQuery:
    def test_minimal_query(self):
        q = UserQuery(raw_query="What is Apple's revenue?")
        assert q.raw_query == "What is Apple's revenue?"
        assert q.intent == "general"
        assert q.companies == []

    def test_full_query(self):
        q = UserQuery(
            raw_query="Compare Apple and Google",
            intent="comparison",
            companies=["Apple", "Google"],
            timeframe="Q3 2025",
        )
        assert q.intent == "comparison"
        assert len(q.companies) == 2

    def test_missing_raw_query_fails(self):
        with pytest.raises(ValidationError):
            UserQuery()


class TestInvestmentReport:
    def test_full_report(self):
        report = InvestmentReport(
            company_name="Apple Inc.",
            company_overview="Apple is a tech company.",
            industry="Technology",
            business_model="Hardware + Services",
            latest_news="Apple reported Q3 earnings.",
            strengths="Strong brand.",
            weaknesses="High prices.",
            financial_highlights="Revenue: $394B",
            growth_opportunities="Services growth.",
            potential_risks="Supply chain risks.",
            investment_summary="Strong buy candidate.",
            sources=["https://apple.com", "Wikipedia"],
        )
        assert report.company_name == "Apple Inc."
        assert "DISCLAIMER" in report.disclaimer
        assert len(report.sources) == 2

    def test_disclaimer_always_present(self):
        report = InvestmentReport(
            company_name="Test",
            company_overview="Overview",
            industry="Tech",
            business_model="SaaS",
            latest_news="News",
            strengths="Strong",
            weaknesses="Weak",
            financial_highlights="$100M revenue",
            growth_opportunities="Growth",
            potential_risks="Risks",
            investment_summary="Summary",
        )
        assert "not constitute financial advice" in report.disclaimer


class TestComparisonTable:
    def test_with_entries(self):
        table = ComparisonTable(
            title="Tech Comparison",
            companies=[
                CompanyComparisonEntry(
                    company_name="Apple",
                    industry="Tech",
                    revenue="$394B",
                    recommendation="Buy",
                ),
                CompanyComparisonEntry(
                    company_name="Google",
                    industry="Tech",
                    revenue="$307B",
                    recommendation="Hold",
                ),
            ],
            summary="Both are strong companies.",
        )
        assert len(table.companies) == 2
        assert "DISCLAIMER" in table.disclaimer


class TestExecutiveSummary:
    def test_basic_summary(self):
        summary = ExecutiveSummary(
            company_name="Apple",
            headline="Apple remains a strong investment.",
            key_points=["Strong brand", "Growing services", "High margins"],
            recommendation="Buy",
            risk_level="low",
        )
        assert summary.recommendation == "Buy"
        assert len(summary.key_points) == 3


class TestEmailPayload:
    def test_basic_payload(self):
        payload = EmailPayload(
            to_email="investor@example.com",
            body="Here is your report.",
        )
        assert "AlphaVest" in payload.subject
        assert payload.attachment_path is None

    def test_with_attachment(self):
        payload = EmailPayload(
            to_email="test@test.com",
            subject="Custom Subject",
            body="Body text",
            attachment_path="/path/to/report.pdf",
        )
        assert payload.attachment_path == "/path/to/report.pdf"


class TestInvestorProfile:
    def test_default_profile(self):
        profile = InvestorProfile(investor_name="John")
        assert profile.risk_profile == "moderate"
        assert profile.investment_interests == []

    def test_full_profile(self):
        profile = InvestorProfile(
            investor_name="Jane",
            investment_interests=["tech", "healthcare"],
            preferred_industries=["Technology", "Biotech"],
            risk_profile="aggressive",
            frequently_researched=["Apple", "Pfizer"],
        )
        assert len(profile.investment_interests) == 2
        assert profile.risk_profile == "aggressive"
