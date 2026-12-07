"""Shared chart styling: one palette, one Plotly look, used by every page."""
import plotly.graph_objects as go

# Energy sources, in stack order (bottom -> top). This order and these colors pass the
# colorblind-safety checks for neighbouring series (with and without Storage).
SOURCE_COLORS = {
    "Coal": "#6a4ce2",
    "Gas & other fossil": "#f47230",
    "Hydro": "#257de0",
    "Bioenergy": "#008a17",
    "Nuclear": "#ee7fac",
    "Solar": "#f2a600",
    "Wind": "#00b894",
    "Storage": "#ec4647",
}
SOURCE_ORDER = list(SOURCE_COLORS)
SOURCE_GROUP = {
    "Coal": "Coal", "Gas": "Gas & other fossil", "Other fossil": "Gas & other fossil",
    "Hydro": "Hydro", "Bioenergy": "Bioenergy", "Other Renewables": "Bioenergy",
    "Other renewables": "Bioenergy", "Nuclear": "Nuclear", "Solar": "Solar", "Wind": "Wind",
    "Battery": "Storage", "Pumped Storage": "Storage",
}

# Two-series comparisons (scenarios, model vs baseline)
SERIES = ["#257de0", "#f47230"]
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#ececec"
REFERENCE = "#9c9c9c"


def style(fig: go.Figure, height: int = 380, legend="top") -> go.Figure:
    """legend: "top" (row under the title), "right" (column, for stacked charts) or False."""
    if legend == "right":
        leg = dict(orientation="v", yanchor="top", y=1, xanchor="left", x=1.02,
                   title_text="", font=dict(color=TEXT_2))
    elif legend:
        leg = dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                   title_text="", font=dict(color=TEXT_2))
    else:
        leg = None
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=8, t=78 if legend == "top" else 44, b=8),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Inter, system-ui, sans-serif", size=13, color=TEXT),
        title=dict(font=dict(size=15, color=TEXT), x=0, xanchor="left", xref="paper",
                   y=0.985, yref="container", yanchor="top"),
        hoverlabel=dict(bgcolor="white", font_size=13, font_color=TEXT, bordercolor=GRID),
        legend=leg,
        showlegend=bool(legend),
        bargap=0.25,
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID, ticks="", tickfont=dict(color=TEXT_2),
                     title_font=dict(color=TEXT_2))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor=GRID, ticks="",
                     tickfont=dict(color=TEXT_2), title_font=dict(color=TEXT_2))
    return fig


CSS = """
<style>
  .block-container {padding-top: 3.6rem; max-width: 1180px;}
  [data-testid="stMetricValue"] {font-size: 1.65rem;}
  [data-testid="stMetricLabel"] p {color: #666666;}
  .tag {display:inline-block; padding:2px 10px; margin:0 6px 6px 0; border-radius:999px;
        background:#eef4fc; color:#1b64be; font-size:0.8rem;}
  .eyebrow {color:#666666; font-size:0.85rem; letter-spacing:0.04em; text-transform:uppercase;}
  .lede {font-size:1.12rem; color:#333333; line-height:1.6;}
  .note {color:#666666; font-size:0.86rem;}
</style>
"""
