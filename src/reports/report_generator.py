"""
Report Generator for FINALYTICS.

Generates structured financial research reports in PDF format.
Reports include: executive summary, financial metrics, market analysis,
news intelligence, risk assessment, and source citations.
"""

from fpdf import FPDF
from datetime import datetime
from typing import Dict, List, Any, Optional
import os
import logging

logger = logging.getLogger(__name__)


class ReportPDF(FPDF):
    """Custom PDF class with FINALYTICS branding."""

    @staticmethod
    def _sanitize(text: str) -> str:
        """Replace Unicode characters with ASCII-safe equivalents for PDF rendering."""
        replacements = {
            '\u2014': '-', '\u2013': '-', '\u2018': "'", '\u2019': "'",
            '\u201c': '"', '\u201d': '"', '\u2022': '-', '\u2026': '...',
            '\u20b9': 'Rs.', '\u2605': '*', '\u2713': '[OK]', '\u2717': '[X]',
            '\u26a0': '[!]', '\U0001f534': '[!]', '\U0001f7e1': '[!]',
            '\U0001f7e2': '[OK]', '\U0001f4a1': '[i]', '\U0001f50d': '[?]',
            '\U0001f4f0': '[N]', '\u2b50': '*',
        }
        import re
        for old, new in replacements.items():
            text = text.replace(old, new)
        # Remove any remaining non-latin-1 characters
        text = text.encode('latin-1', errors='replace').decode('latin-1')
        return text

    def header(self):
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 8, 'FINALYTICS - AI-Powered Banking Research', align='L')
        self.cell(0, 8, datetime.now().strftime('%B %d, %Y'), align='R', new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(102, 126, 234)
        self.set_line_width(0.5)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}}', align='C')

    def section_title(self, title: str):
        self.set_font('Helvetica', 'B', 14)
        self.set_text_color(30, 30, 62)
        self.cell(0, 10, self._sanitize(title), new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(102, 126, 234)
        self.line(10, self.get_y(), 80, self.get_y())
        self.ln(4)

    def sub_title(self, title: str):
        self.set_font('Helvetica', 'B', 11)
        self.set_text_color(60, 60, 100)
        self.cell(0, 8, self._sanitize(title), new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def body_text(self, text: str):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(40, 40, 40)
        self.multi_cell(0, 5.5, self._sanitize(text))
        self.ln(3)

    def metric_row(self, label: str, value: str, is_good: Optional[bool] = None):
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(60, 60, 60)
        self.cell(60, 6, self._sanitize(label))

        if is_good is True:
            self.set_text_color(34, 197, 94)
        elif is_good is False:
            self.set_text_color(239, 68, 68)
        else:
            self.set_text_color(40, 40, 40)

        self.set_font('Helvetica', '', 10)
        self.cell(0, 6, self._sanitize(value), new_x="LMARGIN", new_y="NEXT")

    def alert_box(self, icon: str, message: str, severity: str):
        if severity == 'HIGH':
            self.set_fill_color(254, 226, 226)
        elif severity == 'MEDIUM':
            self.set_fill_color(254, 243, 199)
        else:
            self.set_fill_color(220, 252, 231)

        self.set_font('Helvetica', '', 9)
        self.set_text_color(40, 40, 40)
        self.cell(0, 7, self._sanitize(f"  {icon} {message}"), fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)


class ReportGenerator:
    """Generate structured PDF research reports."""

    def __init__(self, output_dir: str = "data/reports"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def generate_bank_report(
        self,
        bank_name: str,
        profile: Dict[str, Any],
        rag_answer: Optional[str] = None,
        sources: Optional[List[Dict]] = None
    ) -> str:
        """
        Generate a full research report for a single bank.

        Args:
            bank_name: Bank name.
            profile: FusionEngine profile output.
            rag_answer: Optional RAG-generated answer to include.
            sources: Optional source citations.

        Returns:
            Path to generated PDF file.
        """
        pdf = ReportPDF()
        pdf.alias_nb_pages()
        pdf.add_page()

        # ── Title ──
        pdf.set_font('Helvetica', 'B', 22)
        pdf.set_text_color(30, 30, 62)
        pdf.cell(0, 15, f'{bank_name} - Research Report', new_x="LMARGIN", new_y="NEXT")
        pdf.set_font('Helvetica', '', 11)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 8, f'Generated: {datetime.now().strftime("%B %d, %Y at %I:%M %p")}', new_x="LMARGIN", new_y="NEXT")
        pdf.ln(8)

        # ── Risk Score ──
        risk = profile.get('risk_score', {})
        pdf.section_title('Risk Assessment')
        pdf.set_font('Helvetica', 'B', 16)
        label = risk.get('label', 'N/A')
        score = risk.get('score', 'N/A')
        pdf.body_text(f"Overall Risk: {label} ({score}/100)")

        # ── Alerts ──
        alerts = profile.get('alerts', [])
        if alerts:
            pdf.section_title('Alerts & Signals')
            for alert in alerts:
                pdf.alert_box(
                    alert.get('icon', '⚠'),
                    alert.get('message', ''),
                    alert.get('severity', 'LOW')
                )

        # ── Financial Metrics ──
        financials = profile.get('financial_summary', {})
        if financials:
            pdf.section_title('Financial Metrics')
            for metric, value in financials.items():
                # Determine if metric value is good/bad
                is_good = None
                if metric == 'GNPA':
                    try:
                        v = float(value.replace('%', ''))
                        is_good = v < 2.0
                    except: pass
                elif metric == 'ROA':
                    try:
                        v = float(value.replace('%', ''))
                        is_good = v > 1.0
                    except: pass
                elif metric == 'CRAR':
                    try:
                        v = float(value.replace('%', ''))
                        is_good = v > 14.0
                    except: pass

                pdf.metric_row(metric, value, is_good)

        # ── Market Signals ──
        market = profile.get('market_summary', {})
        if market:
            pdf.section_title('Market Signals')
            for sig, value in market.items():
                pdf.metric_row(sig, str(value))

        # ── News Summary ──
        news = profile.get('news_summary', {})
        if news:
            pdf.section_title('News Intelligence')
            dist = news.get('distribution', {})
            pdf.body_text(
                f"Total articles analyzed: {news.get('total_articles', 0)}. "
                f"Positive: {dist.get('POSITIVE', 0)}, "
                f"Negative: {dist.get('NEGATIVE', 0)}, "
                f"Risk: {dist.get('RISK', 0)}, "
                f"Neutral: {dist.get('NEUTRAL', 0)}."
            )
            headlines = news.get('top_headlines', [])
            if headlines:
                pdf.sub_title('Top Headlines')
                for h in headlines[:5]:
                    pdf.body_text(f"  • {h}")

        # ── AI Insight ──
        insight = profile.get('ai_insight', '')
        if insight:
            pdf.section_title('AI-Generated Insight')
            pdf.body_text(insight)

        # ── RAG Answer ──
        if rag_answer:
            pdf.section_title('Research Query Answer')
            pdf.body_text(rag_answer)

        # ── Sources ──
        if sources:
            pdf.section_title('Source Citations')
            for src in sources[:10]:
                pdf.set_font('Helvetica', 'B', 9)
                pdf.set_text_color(60, 60, 60)
                bank = src.get('bank', 'Unknown')
                year = src.get('year', 'Unknown')
                pdf.cell(0, 5, f"[Source {src.get('id', '?')}] {bank} ({year})", new_x="LMARGIN", new_y="NEXT")
                pdf.set_font('Helvetica', '', 8)
                pdf.set_text_color(100, 100, 100)
                pdf.multi_cell(0, 4, src.get('text_preview', '')[:200])
                pdf.ln(2)

        # ── Save ──
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{bank_name}_report_{timestamp}.pdf"
        filepath = os.path.join(self.output_dir, filename)
        pdf.output(filepath)
        logger.info(f"Report saved to: {filepath}")
        return filepath

    def generate_comparison_report(
        self,
        profiles: Dict[str, Dict[str, Any]],
        comparison: Dict[str, Any]
    ) -> str:
        """
        Generate a comparative analysis report for multiple banks.

        Args:
            profiles: Dict of bank_name → FusionEngine profile.
            comparison: FusionEngine.compare_banks() output.

        Returns:
            Path to generated PDF.
        """
        pdf = ReportPDF()
        pdf.alias_nb_pages()
        pdf.add_page()

        # Title
        pdf.set_font('Helvetica', 'B', 22)
        pdf.set_text_color(30, 30, 62)
        bank_names = list(profiles.keys())
        pdf.cell(0, 15, f'Comparative Analysis - {len(bank_names)} Banks', new_x="LMARGIN", new_y="NEXT")
        pdf.set_font('Helvetica', '', 10)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 8, f"Banks: {', '.join(bank_names)}", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(8)

        # Risk Rankings
        pdf.section_title('Risk Rankings')
        rankings = comparison.get('rankings', {})
        risk_rankings = rankings.get('risk', [])
        for i, (bank, prof) in enumerate(risk_rankings):
            score = prof.get('risk_score', {}).get('score', 'N/A')
            label = prof.get('risk_score', {}).get('label', 'N/A')
            pdf.metric_row(f"#{i+1} {bank}", f"{label} (Score: {score}/100)")

        # Per-bank Summary
        for bank, prof in profiles.items():
            pdf.add_page()
            pdf.section_title(f'{bank} - Summary')

            financials = prof.get('financial_summary', {})
            for metric, value in financials.items():
                pdf.metric_row(metric, value)

            insight = prof.get('ai_insight', '')
            if insight:
                pdf.ln(5)
                pdf.sub_title('AI Insight')
                pdf.body_text(insight)

        # Save
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"comparison_report_{timestamp}.pdf"
        filepath = os.path.join(self.output_dir, filename)
        pdf.output(filepath)
        logger.info(f"Comparison report saved to: {filepath}")
        return filepath


# ---------- CLI Test ----------
if __name__ == "__main__":
    gen = ReportGenerator()

    sample_profile = {
        'bank': 'SBI',
        'financial_summary': {'ROA': '1.04%', 'GNPA': '2.78%', 'CRAR': '16.8%'},
        'market_summary': {'RSI': 'NEUTRAL (55)', 'MACD': 'BULLISH'},
        'news_summary': {
            'total_articles': 5,
            'distribution': {'POSITIVE': 3, 'NEGATIVE': 1, 'NEUTRAL': 1, 'RISK': 0},
            'top_headlines': ['SBI Q3 profit surges 84%', 'SBI opens new branches']
        },
        'alerts': [
            {'type': 'OPPORTUNITY', 'severity': 'LOW', 'message': 'Strong ROA at 1.04%', 'icon': '🟢'}
        ],
        'risk_score': {'score': 35, 'label': 'MODERATE RISK', 'color': '#f59e0b'},
        'ai_insight': 'SBI demonstrates strong profitability metrics with improving asset quality...',
    }

    path = gen.generate_bank_report("SBI", sample_profile)
    print(f"Report generated: {path}")
