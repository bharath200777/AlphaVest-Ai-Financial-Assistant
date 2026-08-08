"""
Tests for financial calculation tools.
"""

import pytest
from tools.financial_tools import (
    calculate_revenue_growth,
    calculate_cagr,
    calculate_roi,
    compare_financials,
    generate_comparison_table,
)


class TestRevenueGrowth:
    def test_positive_growth(self):
        result = calculate_revenue_growth.invoke(
            {"previous_revenue": 100_000_000, "current_revenue": 120_000_000}
        )
        assert "20.00%" in result
        assert "Positive growth" in result

    def test_negative_growth(self):
        result = calculate_revenue_growth.invoke(
            {"previous_revenue": 100_000_000, "current_revenue": 80_000_000}
        )
        assert "-20.00%" in result
        assert "declined" in result

    def test_zero_growth(self):
        result = calculate_revenue_growth.invoke(
            {"previous_revenue": 100, "current_revenue": 100}
        )
        assert "0.00%" in result

    def test_zero_previous_revenue(self):
        result = calculate_revenue_growth.invoke(
            {"previous_revenue": 0, "current_revenue": 100}
        )
        assert "Error" in result


class TestCAGR:
    def test_basic_cagr(self):
        result = calculate_cagr.invoke(
            {"beginning_value": 100, "ending_value": 200, "num_years": 5}
        )
        assert "CAGR" in result
        assert "%" in result

    def test_known_cagr(self):
        # 100 → 200 in 1 year = 100% CAGR
        result = calculate_cagr.invoke(
            {"beginning_value": 100, "ending_value": 200, "num_years": 1}
        )
        assert "100.00%" in result

    def test_zero_beginning(self):
        result = calculate_cagr.invoke(
            {"beginning_value": 0, "ending_value": 200, "num_years": 5}
        )
        assert "Error" in result

    def test_zero_years(self):
        result = calculate_cagr.invoke(
            {"beginning_value": 100, "ending_value": 200, "num_years": 0}
        )
        assert "Error" in result


class TestROI:
    def test_positive_roi(self):
        result = calculate_roi.invoke(
            {"cost_of_investment": 1000, "gain_from_investment": 1500}
        )
        assert "50.00%" in result
        assert "Profitable" in result

    def test_negative_roi(self):
        result = calculate_roi.invoke(
            {"cost_of_investment": 1000, "gain_from_investment": 500}
        )
        assert "-50.00%" in result
        assert "loss" in result

    def test_zero_cost(self):
        result = calculate_roi.invoke(
            {"cost_of_investment": 0, "gain_from_investment": 100}
        )
        assert "Error" in result


class TestCompareFinancials:
    def test_valid_comparison(self):
        import json

        data = json.dumps([
            {"name": "Apple", "revenue": 394_000_000_000, "growth": 8.1},
            {"name": "Microsoft", "revenue": 211_000_000_000, "growth": 12.4},
        ])
        result = compare_financials.invoke({"companies_json": data})
        assert "Apple" in result
        assert "Microsoft" in result
        assert "Financial Comparison" in result

    def test_invalid_json(self):
        result = compare_financials.invoke({"companies_json": "not json"})
        assert "Error" in result

    def test_empty_array(self):
        result = compare_financials.invoke({"companies_json": "[]"})
        assert "Error" in result


class TestGenerateComparisonTable:
    def test_basic_comparison(self):
        result = generate_comparison_table.invoke({
            "company_a_name": "Apple",
            "company_b_name": "Google",
            "company_a_revenue": 394_000_000_000,
            "company_b_revenue": 307_000_000_000,
            "company_a_growth": 8.1,
            "company_b_growth": 13.6,
        })
        assert "Apple" in result
        assert "Google" in result
        assert "Revenue" in result
