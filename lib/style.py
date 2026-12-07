"""Shared chart styling: one palette, one Plotly look, used by every page."""
import plotly.graph_objects as go

# Energy sources, in stack order (bottom -> top). This order and these colors pass the
# colorblind-safety checks for neighbouring series (with and without Storage).
# Dark-surface steps of the palette (validated against the #16171a background).
SOURCE_COLORS = {
    "Coal": "#9887ef",
    "Gas & oil": "#e76624",
    "Hydro": "#338ced",
    "Bioenergy": "#0aac23",
    "Nuclear": "#e24d8b",
    "Solar": "#d28e05",
    "Wind": "#00a888",
    "Storage": "#eb6263",
}
SOURCE_ORDER = list(SOURCE_COLORS)
SOURCE_GROUP = {
    "Coal": "Coal", "Gas": "Gas & oil", "Other fossil": "Gas & oil",
    "Hydro": "Hydro", "Bioenergy": "Bioenergy", "Other Renewables": "Bioenergy",
    "Other renewables": "Bioenergy", "Nuclear": "Nuclear", "Solar": "Solar", "Wind": "Wind",
    "Battery": "Storage", "Pumped Storage": "Storage",
}

# Two-series comparisons (scenarios, model vs baseline)
SERIES = ["#338ced", "#e76624"]
TEXT = "#e8e9eb"
TEXT_2 = "#9aa0a8"
GRID = "#2a2d33"
REFERENCE = "#6b7079"
SURFACE = "#1c1d21"   # card / chart panel
GAP = "#1c1d21"       # thin separator between stacked segments = panel colour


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
        margin=dict(l=20, r=20, t=84 if legend == "top" else 52, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, system-ui, sans-serif", size=13, color=TEXT),
        title=dict(font=dict(size=15, color=TEXT), x=0, xanchor="left", xref="container", pad=dict(l=20),
                   y=0.975, yref="container", yanchor="top"),
        hoverlabel=dict(bgcolor="#26282d", font_size=13, font_color=TEXT, bordercolor="#3a3d44"),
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
  .block-container {padding-top: 3.4rem; max-width: 1180px;}

  /* headings: tight, with a soft silver gradient on the page title */
  h1, h2, h3, h4 {letter-spacing: -0.02em;}
  h1 {background: linear-gradient(92deg, #ffffff 0%, #c9ced6 55%, #8b929c 100%);
      -webkit-background-clip: text; background-clip: text; color: transparent !important;}

  /* metric tiles */
  [data-testid="stMetric"] {background: #1c1d21; border: 1px solid #2a2d33; border-radius: 14px;
      padding: 14px 18px 12px;}
  [data-testid="stMetricValue"] {font-size: 1.6rem; font-weight: 600; letter-spacing: -0.02em;}
  [data-testid="stMetricLabel"] p {color: #9aa0a8; font-size: 0.82rem;}

  /* chart panels */
  [data-testid="stPlotlyChart"] {background: #1c1d21; border: 1px solid #2a2d33; border-radius: 16px;
      overflow: hidden;}

  /* bordered containers become raised cards */
  div[class*="st-key-card"] {
      background: linear-gradient(180deg, #1f2125 0%, #1a1b1f 100%) !important;
      border-color: #2c2f35 !important; border-radius: 18px !important;
      box-shadow: 0 1px 0 rgba(255,255,255,0.03) inset, 0 12px 32px rgba(0,0,0,0.25);}
  div[class*="st-key-card"] {padding: 22px 24px !important; border: 1px solid #2c2f35 !important;}
  div[class*="st-key-card"] [data-testid="stMetric"] {background: #16171a;}

  /* tabs */
  [data-baseweb="tab-list"] {gap: 6px; border-bottom: 1px solid #2a2d33;}
  [data-baseweb="tab"] {padding: 8px 14px; border-radius: 10px 10px 0 0;}
  [data-baseweb="tab"][aria-selected="true"] {background: #1f2125;}

  /* small pieces */
  .tag {display:inline-block; padding:3px 11px; margin:0 6px 6px 0; border-radius:999px;
        background:#24272c; border:1px solid #33373e; color:#c5cad3; font-size:0.78rem;}
  .eyebrow {color:#8ab4f8; font-size:0.78rem; font-weight:600; letter-spacing:0.12em;
            text-transform:uppercase;}
  .lede {font-size:1.1rem; color:#b9bec6; line-height:1.65;}
  .lede b {color:#ffffff; font-weight:600;}
  .note {color:#9aa0a8; font-size:0.86rem;}
  hr {border-color: #2a2d33;}
  .status {display:inline-flex; align-items:center; gap:8px; padding:4px 12px; margin-bottom:14px;
           border-radius:999px; background:#1b2a1f; border:1px solid #27412e; color:#9fe0b0;
           font-size:0.8rem;}
  .status .dot {width:7px; height:7px; border-radius:50%; background:#3ddc84;
                box-shadow:0 0 0 3px rgba(61,220,132,0.18);}
</style>
"""
