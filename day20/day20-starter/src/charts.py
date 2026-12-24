"""Day 8: Plotly charts. Given code: you do not need to change this file.

Each function takes a table from src/eda.py or src/promo.py and returns a Plotly figure.
save() writes the figure as an HTML file you open in your browser. It works offline.
If plotly is not installed, the tables still print and the charts are skipped.
"""
from pathlib import Path

try:
    import plotly.express as px
except ImportError:  # laptop without plotly: tables still work
    px = None

CHART_DIR = Path("results/charts")
_warned = False


def line(table, x, y, title):
    """A line chart: use it for values over time."""
    return px.line(table, x=x, y=y, title=title, markers=True) if px else None


def bar(table, x, y, title, color=None):
    """A bar chart: use it to compare groups."""
    return px.bar(table, x=x, y=y, title=title, color=color, text=y) if px else None


def save(fig, name):
    """Write results/charts/<name>.html and return its path.

    include_plotlyjs="directory" writes plotly.min.js once next to the charts,
    so the charts open with no internet.
    """
    global _warned
    if fig is None:
        if not _warned:
            print("\n(plotly is not installed: charts skipped)")
            _warned = True
        return None
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    path = CHART_DIR / f"{name}.html"
    fig.write_html(path, include_plotlyjs="directory")
    return path
