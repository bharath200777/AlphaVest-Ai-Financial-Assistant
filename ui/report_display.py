"""
Report display component.

Handles:
- Full investment report rendering (11 sections)
- Comparison tables
- Financial calculation displays
- Download buttons (TXT / PDF)
- Final recommendation with disclaimer
"""

import streamlit as st
import pandas as pd

from models.report_models import InvestmentReport, ComparisonTable
from services.report_exporter import ReportExporter
from chains.report_chain import format_report_as_text


def render_report_section():
    """Render the report display area if a report exists."""
    report = st.session_state.get("current_report")
    comparison = st.session_state.get("comparison_data")

    if report:
        _render_investment_report(report)

    if comparison:
        _render_comparison_table(comparison)


def _render_investment_report(report: InvestmentReport):
    """Render a full investment report with expandable sections."""
    st.markdown("---")
    st.markdown(f"## 📝 Investment Report: {report.company_name}")

    # Sections 1-3: Always visible
    st.markdown(
        f'<div class="report-section">'
        f"<h3>1. Company Overview</h3>{report.company_overview}</div>",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            f'<div class="report-section">'
            f"<h3>2. Industry</h3>{report.industry}</div>",
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f'<div class="report-section">'
            f"<h3>3. Business Model</h3>{report.business_model}</div>",
            unsafe_allow_html=True,
        )

    # Section 4: Latest News (expandable)
    with st.expander("📰 4. Latest News", expanded=False):
        st.markdown(report.latest_news)

    # Sections 5-6: Strengths & Weaknesses side by side
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 💪 5. Strengths")
        st.markdown(report.strengths)
    with col2:
        st.markdown("#### ⚠️ 6. Weaknesses")
        st.markdown(report.weaknesses)

    # Section 7: Financial Highlights (expandable)
    with st.expander("📊 7. Financial Highlights", expanded=True):
        st.markdown(report.financial_highlights)

    # Section 8: Growth Opportunities
    st.markdown("#### 🚀 8. Growth Opportunities")
    st.markdown(report.growth_opportunities)

    # Section 9: Potential Risks
    with st.expander("⚡ 9. Potential Risks", expanded=False):
        st.markdown(report.potential_risks)

    # Section 10: Investment Summary (Final Recommendation)
    with st.expander("✅ 10. Investment Summary & Recommendation", expanded=True):
        st.markdown(report.investment_summary)

    # Section 11: Sources
    with st.expander("🔗 11. Sources", expanded=False):
        for source in report.sources:
            st.markdown(f"- {source}")

    # Disclaimer
    st.markdown(
        f'<div class="disclaimer">{report.disclaimer}</div>',
        unsafe_allow_html=True,
    )

    # Download buttons
    _render_download_buttons(report)


def _render_comparison_table(comparison: ComparisonTable):
    """Render a multi-company comparison table."""
    st.markdown("---")
    st.markdown(f"## 📊 {comparison.title}")

    if comparison.companies:
        # Build DataFrame
        data = []
        for entry in comparison.companies:
            row = {
                "Company": entry.company_name,
                "Industry": entry.industry,
                "Revenue": entry.revenue or "N/A",
                "Revenue Growth": entry.revenue_growth or "N/A",
                "Market Cap": entry.market_cap or "N/A",
                "ROI": entry.roi or "N/A",
                "CAGR": entry.cagr or "N/A",
                "Recommendation": entry.recommendation,
            }
            data.append(row)

        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True, hide_index=True)

        # Strengths & Risks detail
        for entry in comparison.companies:
            with st.expander(f"Details: {entry.company_name}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**Strengths:** {entry.strengths}")
                with col2:
                    st.markdown(f"**Risks:** {entry.risks}")

    if comparison.summary:
        st.markdown("### Summary")
        st.markdown(comparison.summary)

    st.markdown(
        f'<div class="disclaimer">{comparison.disclaimer}</div>',
        unsafe_allow_html=True,
    )


def _render_download_buttons(report: InvestmentReport):
    """Render TXT and PDF download buttons for a report."""
    st.markdown("### ⬇️ Download Report")

    exporter = ReportExporter()
    col1, col2 = st.columns(2)

    with col1:
        txt_content = exporter.get_txt_content(report)
        st.download_button(
            label="📄 Download TXT",
            data=txt_content,
            file_name=f"{report.company_name}_report.txt",
            mime="text/plain",
            use_container_width=True,
        )

    with col2:
        try:
            pdf_bytes = exporter.get_pdf_bytes(report)
            st.download_button(
                label="📕 Download PDF",
                data=pdf_bytes,
                file_name=f"{report.company_name}_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        except Exception as e:
            st.error(f"PDF generation failed: {str(e)}")
