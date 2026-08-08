"""
Financial calculation tools: revenue growth, CAGR, ROI, and comparison tables.
All tools are decorated with @tool for LangChain agent integration.
"""

import json

from langchain_core.tools import tool


@tool
def calculate_revenue_growth(
    previous_revenue: float, current_revenue: float
) -> str:
    """
    Calculate the revenue growth percentage between two periods.

    Args:
        previous_revenue: Revenue in the earlier period (e.g. 100000000)
        current_revenue: Revenue in the later period (e.g. 120000000)

    Returns:
        A formatted string with the growth percentage and breakdown.
    """
    if previous_revenue == 0:
        return "Error: Previous revenue cannot be zero."

    growth = ((current_revenue - previous_revenue) / abs(previous_revenue)) * 100

    return (
        f"**Revenue Growth Calculation**\n\n"
        f"Previous Revenue: ${previous_revenue:,.2f}\n"
        f"Current Revenue: ${current_revenue:,.2f}\n"
        f"Change: ${current_revenue - previous_revenue:,.2f}\n"
        f"**Revenue Growth: {growth:+.2f}%**\n\n"
        f"{'📈 Positive growth' if growth > 0 else '📉 Revenue declined'}"
    )


@tool
def calculate_cagr(
    beginning_value: float, ending_value: float, num_years: float
) -> str:
    """
    Calculate the Compound Annual Growth Rate (CAGR).

    CAGR = (Ending Value / Beginning Value) ^ (1 / Years) - 1

    Args:
        beginning_value: The starting value (e.g. initial investment or revenue)
        ending_value: The ending value
        num_years: Number of years in the period

    Returns:
        A formatted string with the CAGR percentage and breakdown.
    """
    if beginning_value <= 0:
        return "Error: Beginning value must be positive."
    if num_years <= 0:
        return "Error: Number of years must be positive."

    cagr = ((ending_value / beginning_value) ** (1 / num_years) - 1) * 100

    return (
        f"**CAGR Calculation**\n\n"
        f"Beginning Value: ${beginning_value:,.2f}\n"
        f"Ending Value: ${ending_value:,.2f}\n"
        f"Period: {num_years} years\n"
        f"**CAGR: {cagr:.2f}%**\n\n"
        f"Formula: (${ending_value:,.2f} / ${beginning_value:,.2f})^(1/{num_years}) - 1"
    )


@tool
def calculate_roi(cost_of_investment: float, gain_from_investment: float) -> str:
    """
    Calculate Return on Investment (ROI).

    ROI = ((Gain - Cost) / Cost) * 100

    Args:
        cost_of_investment: Total cost of the investment
        gain_from_investment: Total return or current value of the investment

    Returns:
        A formatted string with the ROI percentage and breakdown.
    """
    if cost_of_investment == 0:
        return "Error: Cost of investment cannot be zero."

    net_profit = gain_from_investment - cost_of_investment
    roi = (net_profit / abs(cost_of_investment)) * 100

    return (
        f"**ROI Calculation**\n\n"
        f"Cost of Investment: ${cost_of_investment:,.2f}\n"
        f"Current/Gain Value: ${gain_from_investment:,.2f}\n"
        f"Net Profit/Loss: ${net_profit:,.2f}\n"
        f"**ROI: {roi:+.2f}%**\n\n"
        f"{'✅ Profitable investment' if roi > 0 else '❌ Investment at a loss'}"
    )


@tool
def compare_financials(companies_json: str) -> str:
    """
    Compare financial metrics across multiple companies.

    Input must be a JSON string representing a list of company objects.
    Each object should have keys like: name, revenue, market_cap, growth, etc.

    Args:
        companies_json: JSON string, e.g.
            '[{"name": "Apple", "revenue": 394000000000, "growth": 8.1},
              {"name": "Microsoft", "revenue": 211000000000, "growth": 12.4}]'

    Returns:
        A formatted comparison table as a string.
    """
    try:
        companies = json.loads(companies_json)
    except json.JSONDecodeError:
        return "Error: Invalid JSON input. Please provide a valid JSON array."

    if not companies or not isinstance(companies, list):
        return "Error: Input must be a non-empty JSON array of company objects."

    # Determine all unique keys across all companies
    all_keys = set()
    for company in companies:
        all_keys.update(company.keys())

    # Always put 'name' first
    ordered_keys = ["name"] if "name" in all_keys else []
    ordered_keys += sorted(k for k in all_keys if k != "name")

    # Build header
    header = " | ".join(k.replace("_", " ").title() for k in ordered_keys)
    separator = " | ".join("---" for _ in ordered_keys)

    # Build rows
    rows = []
    for company in companies:
        values = []
        for key in ordered_keys:
            val = company.get(key, "N/A")
            if isinstance(val, (int, float)) and key != "name":
                if val >= 1_000_000_000:
                    values.append(f"${val / 1_000_000_000:.1f}B")
                elif val >= 1_000_000:
                    values.append(f"${val / 1_000_000:.1f}M")
                else:
                    values.append(f"{val:,.2f}")
            else:
                values.append(str(val))
        rows.append(" | ".join(values))

    table = f"**Financial Comparison**\n\n| {header} |\n| {separator} |\n"
    for row in rows:
        table += f"| {row} |\n"

    return table


@tool
def generate_comparison_table(
    company_a_name: str,
    company_b_name: str,
    company_a_revenue: float,
    company_b_revenue: float,
    company_a_growth: float,
    company_b_growth: float,
) -> str:
    """
    Generate a quick side-by-side comparison table for two companies.

    Args:
        company_a_name: Name of the first company
        company_b_name: Name of the second company
        company_a_revenue: Revenue of company A
        company_b_revenue: Revenue of company B
        company_a_growth: Growth rate (%) of company A
        company_b_growth: Growth rate (%) of company B

    Returns:
        A formatted markdown comparison table.
    """

    def fmt_revenue(val: float) -> str:
        if val >= 1_000_000_000:
            return f"${val / 1_000_000_000:.1f}B"
        if val >= 1_000_000:
            return f"${val / 1_000_000:.1f}M"
        return f"${val:,.2f}"

    return (
        f"**Comparison: {company_a_name} vs {company_b_name}**\n\n"
        f"| Metric | {company_a_name} | {company_b_name} |\n"
        f"| --- | --- | --- |\n"
        f"| Revenue | {fmt_revenue(company_a_revenue)} | {fmt_revenue(company_b_revenue)} |\n"
        f"| Growth Rate | {company_a_growth:+.1f}% | {company_b_growth:+.1f}% |\n"
        f"| Revenue Leader | {'✅' if company_a_revenue >= company_b_revenue else ''} "
        f"| {'✅' if company_b_revenue > company_a_revenue else ''} |\n"
        f"| Growth Leader | {'✅' if company_a_growth >= company_b_growth else ''} "
        f"| {'✅' if company_b_growth > company_a_growth else ''} |\n"
    )


# Export list for agent tool registration
financial_tools = [
    calculate_revenue_growth,
    calculate_cagr,
    calculate_roi,
    compare_financials,
    generate_comparison_table,
]
