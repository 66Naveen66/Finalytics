"""
Temporal Analysis Module for FINALYTICS.

Generates Plotly-based trend charts and comparison visualizations
for financial metrics across banks and time periods.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import List, Dict, Any, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TemporalAnalyzer:
    """Analyze and visualize financial metrics over time."""

    # Color palette for consistent bank colors
    BANK_COLORS = {
        'SBI': '#1a73e8',
        'HDFC': '#004b87',
        'ICICI': '#f37021',
        'Axis': '#97144d',
        'Kotak': '#ed1c24',
        'PNB': '#00529b',
        'BOB': '#f58220',
        'Canara': '#1c3a6b',
    }

    def plot_trend(
        self,
        bank_name: str,
        metric_name: str,
        data: pd.DataFrame
    ) -> go.Figure:
        """
        Plot a single metric trend for one bank.

        Args:
            bank_name: Bank name.
            metric_name: Metric to plot (ROA, GNPA, etc.).
            data: DataFrame with columns ['year', 'value'].

        Returns:
            Plotly Figure object.
        """
        color = self.BANK_COLORS.get(bank_name, '#333333')

        fig = px.line(
            data,
            x='year',
            y='value',
            title=f"{bank_name} — {metric_name} Trend",
            markers=True,
            color_discrete_sequence=[color]
        )

        fig.update_layout(
            xaxis_title="Fiscal Year",
            yaxis_title=f"{metric_name} (%)",
            template="plotly_white",
            font=dict(family="Inter, sans-serif", size=13),
            hovermode="x unified",
            title_font_size=18
        )

        fig.update_traces(
            line=dict(width=3),
            marker=dict(size=8)
        )

        return fig

    def compare_banks(
        self,
        banks_data: Dict[str, pd.DataFrame],
        metric_name: str,
        title: Optional[str] = None
    ) -> go.Figure:
        """
        Compare a metric across multiple banks over time.

        Args:
            banks_data: Dict mapping bank_name -> DataFrame with ['year', 'value'].
            metric_name: Metric being compared.
            title: Optional custom title.

        Returns:
            Plotly Figure object.
        """
        fig = go.Figure()

        for bank_name, data in banks_data.items():
            color = self.BANK_COLORS.get(bank_name, None)
            fig.add_trace(go.Scatter(
                x=data['year'],
                y=data['value'],
                mode='lines+markers',
                name=bank_name,
                line=dict(width=3, color=color),
                marker=dict(size=8)
            ))

        fig.update_layout(
            title=title or f"{metric_name} — Bank Comparison",
            xaxis_title="Fiscal Year",
            yaxis_title=f"{metric_name} (%)",
            template="plotly_white",
            font=dict(family="Inter, sans-serif", size=13),
            hovermode="x unified",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            ),
            title_font_size=18
        )

        return fig

    def plot_metric_dashboard(
        self,
        bank_name: str,
        metrics_data: Dict[str, pd.DataFrame]
    ) -> go.Figure:
        """
        Create a multi-metric dashboard for a single bank.

        Args:
            bank_name: Bank name.
            metrics_data: Dict mapping metric_name -> DataFrame with ['year', 'value'].

        Returns:
            Plotly Figure with subplots.
        """
        from plotly.subplots import make_subplots

        n_metrics = len(metrics_data)
        cols = min(n_metrics, 2)
        rows = (n_metrics + cols - 1) // cols

        fig = make_subplots(
            rows=rows, cols=cols,
            subplot_titles=list(metrics_data.keys()),
            vertical_spacing=0.12
        )

        color = self.BANK_COLORS.get(bank_name, '#1a73e8')

        for i, (metric_name, data) in enumerate(metrics_data.items()):
            row = (i // cols) + 1
            col = (i % cols) + 1

            fig.add_trace(
                go.Scatter(
                    x=data['year'],
                    y=data['value'],
                    mode='lines+markers',
                    name=metric_name,
                    line=dict(width=2, color=color),
                    marker=dict(size=6),
                    showlegend=False
                ),
                row=row, col=col
            )

        fig.update_layout(
            title=f"{bank_name} — Financial Metrics Dashboard",
            template="plotly_white",
            font=dict(family="Inter, sans-serif", size=12),
            height=300 * rows,
            title_font_size=18
        )

        return fig


class PeerComparator:
    """Cross-bank metric comparison tables and rankings."""

    def create_comparison_table(
        self,
        banks_metrics: Dict[str, Dict[str, float]],
        year: int
    ) -> pd.DataFrame:
        """
        Create a comparison table for a given year.

        Args:
            banks_metrics: Dict of {bank_name: {metric: value}}.
            year: Fiscal year.

        Returns:
            DataFrame with banks as rows and metrics as columns.
        """
        df = pd.DataFrame(banks_metrics).T
        df.index.name = 'Bank'
        df = df.reset_index()
        return df

    def rank_banks(
        self,
        banks_metrics: Dict[str, Dict[str, float]],
        metric: str,
        ascending: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Rank banks by a specific metric.

        Args:
            banks_metrics: Dict of {bank_name: {metric: value}}.
            metric: Metric to rank by.
            ascending: If True, lower is better (e.g., GNPA). 
                       If False, higher is better (e.g., ROA).

        Returns:
            Sorted list of {bank, value, rank}.
        """
        items = []
        for bank, metrics in banks_metrics.items():
            value = metrics.get(metric)
            if value is not None:
                items.append({'bank': bank, 'value': value})

        items.sort(key=lambda x: x['value'], reverse=not ascending)

        for i, item in enumerate(items):
            item['rank'] = i + 1

        return items


# ---------- CLI Test ----------
if __name__ == "__main__":
    analyzer = TemporalAnalyzer()

    # Sample data
    sbi_roa = pd.DataFrame({
        'year': [2020, 2021, 2022, 2023, 2024],
        'value': [0.38, 0.48, 0.67, 0.91, 1.04]
    })

    fig = analyzer.plot_trend("SBI", "ROA", sbi_roa)
    print("Single bank trend chart created.")

    # Multi-bank comparison
    hdfc_roa = pd.DataFrame({
        'year': [2020, 2021, 2022, 2023, 2024],
        'value': [1.89, 1.97, 2.03, 2.07, 1.94]
    })

    fig2 = analyzer.compare_banks(
        {'SBI': sbi_roa, 'HDFC': hdfc_roa},
        'ROA'
    )
    print("Bank comparison chart created.")

    # Peer comparison
    comparator = PeerComparator()
    rankings = comparator.rank_banks(
        {'SBI': {'ROA': 1.04}, 'HDFC': {'ROA': 1.94}, 'ICICI': {'ROA': 2.40}},
        'ROA',
        ascending=False
    )
    print(f"\nROA Rankings (FY2024):")
    for r in rankings:
        print(f"  #{r['rank']} {r['bank']}: {r['value']}%")
