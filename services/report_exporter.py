"""
Report exporter — converts InvestmentReport to downloadable TXT and PDF.
"""

from pathlib import Path
from datetime import datetime

from models.report_models import InvestmentReport, ComparisonTable
from chains.report_chain import format_report_as_text


class ReportExporter:
    """Export investment reports to TXT and PDF formats."""

    def __init__(self, output_dir: str = "./data/exports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _generate_filename(self, company_name: str, extension: str) -> Path:
        """Generate a timestamped filename."""
        clean_name = company_name.replace(" ", "_").replace("/", "_")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return self.output_dir / f"{clean_name}_report_{timestamp}.{extension}"

    # ── TXT Export ───────────────────────────────────────────────────

    def export_txt(self, report: InvestmentReport) -> str:
        """
        Export an InvestmentReport to a .txt file.

        Returns:
            Path to the generated file.
        """
        filepath = self._generate_filename(report.company_name, "txt")
        text = format_report_as_text(report)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(text)

        return str(filepath)

    def get_txt_content(self, report: InvestmentReport) -> str:
        """Get report as text string (for st.download_button)."""
        return format_report_as_text(report)

    # ── PDF Export ───────────────────────────────────────────────────

    def export_pdf(self, report: InvestmentReport) -> str:
        """
        Export an InvestmentReport to a .pdf file.

        Returns:
            Path to the generated file.
        """
        filepath = self._generate_filename(report.company_name, "pdf")

        from fpdf import FPDF

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        # Title
        pdf.set_font("Helvetica", "B", 18)
        pdf.cell(0, 12, "AlphaVest Capital", new_x="LMARGIN", new_y="NEXT", align="C")
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(
            0, 10,
            f"Investment Report: {report.company_name}",
            new_x="LMARGIN", new_y="NEXT", align="C",
        )
        pdf.ln(5)

        # Sections
        sections = [
            ("1. Company Overview", report.company_overview),
            ("2. Industry", report.industry),
            ("3. Business Model", report.business_model),
            ("4. Latest News", report.latest_news),
            ("5. Strengths", report.strengths),
            ("6. Weaknesses", report.weaknesses),
            ("7. Financial Highlights", report.financial_highlights),
            ("8. Growth Opportunities", report.growth_opportunities),
            ("9. Potential Risks", report.potential_risks),
            ("10. Investment Summary", report.investment_summary),
        ]

        for title, content in sections:
            pdf.set_font("Helvetica", "B", 12)
            pdf.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 10)
            # Handle encoding — replace unsupported chars
            safe_content = content.encode("latin-1", "replace").decode("latin-1")
            pdf.multi_cell(0, 5, safe_content)
            pdf.ln(3)

        # Sources
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "11. Sources", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for source in report.sources:
            safe_source = source.encode("latin-1", "replace").decode("latin-1")
            pdf.multi_cell(0, 5, f"  - {safe_source}")

        # Disclaimer
        pdf.ln(5)
        pdf.set_font("Helvetica", "I", 9)
        safe_disclaimer = report.disclaimer.encode("latin-1", "replace").decode(
            "latin-1"
        )
        pdf.multi_cell(0, 4, safe_disclaimer)

        # Date
        pdf.ln(3)
        pdf.set_font("Helvetica", "", 8)
        pdf.cell(
            0, 5,
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            new_x="LMARGIN", new_y="NEXT", align="R",
        )

        pdf.output(str(filepath))
        return str(filepath)

    def get_pdf_bytes(self, report: InvestmentReport) -> bytes:
        """Get report as PDF bytes (for st.download_button)."""
        filepath = self.export_pdf(report)
        with open(filepath, "rb") as f:
            return f.read()

    # ── Comparison Export ────────────────────────────────────────────

    def export_comparison_txt(self, comparison: ComparisonTable) -> str:
        """Export a ComparisonTable to a .txt file."""
        filepath = self.output_dir / f"comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

        lines = [f"# {comparison.title}\n"]
        for entry in comparison.companies:
            lines.append(f"## {entry.company_name}")
            if entry.industry:
                lines.append(f"Industry: {entry.industry}")
            if entry.revenue:
                lines.append(f"Revenue: {entry.revenue}")
            if entry.revenue_growth:
                lines.append(f"Revenue Growth: {entry.revenue_growth}")
            if entry.market_cap:
                lines.append(f"Market Cap: {entry.market_cap}")
            if entry.strengths:
                lines.append(f"Strengths: {entry.strengths}")
            if entry.risks:
                lines.append(f"Risks: {entry.risks}")
            if entry.recommendation:
                lines.append(f"Recommendation: {entry.recommendation}")
            lines.append("")

        if comparison.summary:
            lines.extend(["## Summary", comparison.summary, ""])

        lines.extend(["---", comparison.disclaimer])

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return str(filepath)
