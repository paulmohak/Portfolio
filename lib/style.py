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
  :root {
    --bg: #131417; --panel: #1b1c20; --panel-2: #202227; --line: #2a2d33; --line-2: #383c44;
    --text: #e8e9eb; --muted: #9aa0a8; --accent: #8ab4f8; --accent-2: #b39cf5;
    --ease: cubic-bezier(.22,.61,.36,1);
  }

  /* ---------- page background: soft glows that stay put while you scroll ---------- */
  .stApp {
    background:
      radial-gradient(900px 520px at 8% -8%, rgba(138,180,248,0.13), transparent 60%),
      radial-gradient(760px 480px at 102% 4%, rgba(179,156,245,0.10), transparent 62%),
      radial-gradient(900px 700px at 50% 120%, rgba(0,168,136,0.06), transparent 60%),
      linear-gradient(180deg, #17181c 0%, #131417 55%, #111215 100%) !important;
    background-attachment: fixed !important;
  }
  [data-testid="stHeader"] {background: transparent !important;}
  [data-testid="stSidebar"] {
    background: linear-gradient(180deg, #15161a 0%, #101114 100%) !important;
    border-right: 1px solid #22242a;}
  .block-container {padding-top: 2.6rem; padding-bottom: 4rem; max-width: 1180px;}

  /* ---------- entrance animation for each page ---------- */
  @keyframes rise {from {opacity: 0; transform: translateY(10px);} to {opacity: 1; transform: none;}}
  .stMainBlockContainer > div > div > div[data-testid="stVerticalBlock"] > div {
    animation: rise .55s var(--ease) both;}
  .stMainBlockContainer > div > div > div[data-testid="stVerticalBlock"] > div:nth-child(2) {animation-delay: .04s;}
  .stMainBlockContainer > div > div > div[data-testid="stVerticalBlock"] > div:nth-child(3) {animation-delay: .08s;}
  .stMainBlockContainer > div > div > div[data-testid="stVerticalBlock"] > div:nth-child(4) {animation-delay: .12s;}
  .stMainBlockContainer > div > div > div[data-testid="stVerticalBlock"] > div:nth-child(5) {animation-delay: .16s;}
  .stMainBlockContainer > div > div > div[data-testid="stVerticalBlock"] > div:nth-child(n+6) {animation-delay: .2s;}
  @media (prefers-reduced-motion: reduce) {* {animation: none !important; transition: none !important;}}

  /* ---------- type ---------- */
  h1, h2, h3, h4 {letter-spacing: -0.022em;}
  h1, .page-title {
    background: linear-gradient(95deg, #ffffff 0%, #d6dae1 45%, #9aa3b0 100%);
    -webkit-background-clip: text; background-clip: text; color: transparent !important;
    font-size: 2.6rem !important; line-height: 1.12 !important; font-weight: 750 !important;
    margin: 0.4rem 0 0.9rem !important; padding: 0 !important;}
  .lede {font-size: 1.08rem; color: #b6bbc4; line-height: 1.7; max-width: 900px; margin-bottom: 1.1rem;}
  .lede b {color: #fff; font-weight: 600;}
  .note {color: var(--muted); font-size: 0.88rem; line-height: 1.55;}
  .eyebrow {color: var(--accent); font-size: 0.74rem; font-weight: 650; letter-spacing: 0.14em;
            text-transform: uppercase;}

  /* ---------- top bar: eyebrow left, profile chip right ---------- */
  .topbar {display: flex; align-items: center; justify-content: space-between; gap: 16px;}
  .chip {display: inline-flex; align-items: center; gap: 10px; padding: 4px 14px 4px 4px;
         border-radius: 999px; text-decoration: none !important; color: var(--text) !important;
         background: linear-gradient(180deg, rgba(255,255,255,0.05), rgba(255,255,255,0.015));
         border: 1px solid var(--line); transition: all .25s var(--ease);}
  .chip:hover {border-color: var(--line-2); transform: translateY(-1px);
               box-shadow: 0 8px 24px rgba(0,0,0,0.35), 0 0 0 4px rgba(138,180,248,0.07);}
  .chip span {display: flex; flex-direction: column; line-height: 1.15;}
  .chip b {font-size: 0.84rem; font-weight: 600;}
  .chip small {font-size: 0.72rem; color: var(--muted);}

  /* ---------- avatar ---------- */
  .avatar {display: inline-flex; align-items: center; justify-content: center; flex: none;
           border-radius: 50%; overflow: hidden; position: relative;
           background: linear-gradient(135deg, #2b3a55, #3a2f5c);}
  .avatar img {width: 100%; height: 100%; object-fit: cover; border-radius: 50%;}
  .avatar .initials {font-weight: 700; color: #e9ecf3; letter-spacing: 0.02em;}
  .avatar.ring {padding: 3px; background: linear-gradient(135deg, #8ab4f8, #b39cf5 55%, #00a888);
                box-shadow: 0 0 0 6px rgba(138,180,248,0.07), 0 20px 50px rgba(0,0,0,0.45);}
  .avatar.ring img, .avatar.ring .initials {border: 3px solid #16171a; border-radius: 50%;}
  .avatar.ring .initials {width: 100%; height: 100%; display: flex; align-items: center;
                          justify-content: center; background: linear-gradient(135deg, #25324a, #33294f);}

  /* ---------- home hero ---------- */
  .hero {display: flex; align-items: center; justify-content: space-between; gap: 40px; margin-bottom: 0.4rem;}
  .hero-text {flex: 1 1 auto; min-width: 0;}
  .hero-photo {flex: none; transition: transform .4s var(--ease);}
  .hero-photo:hover {transform: translateY(-3px) rotate(-1deg);}
  @media (max-width: 760px) {.hero {flex-direction: column-reverse; align-items: flex-start;}}

  /* ---------- buttons (HTML links styled as buttons) ---------- */
  .actions {display: flex; flex-wrap: wrap; gap: 10px; margin: 0.2rem 0 1.4rem;}
  .btn {display: inline-flex; align-items: center; gap: 8px; padding: 9px 18px; border-radius: 12px;
        font-size: 0.9rem; font-weight: 550; text-decoration: none !important; color: var(--text) !important;
        background: linear-gradient(180deg, #23252b, #1c1d22); border: 1px solid var(--line);
        transition: all .25s var(--ease);}
  .btn:hover {border-color: rgba(138,180,248,0.55); transform: translateY(-2px);
              box-shadow: 0 10px 26px rgba(0,0,0,0.35), 0 0 0 4px rgba(138,180,248,0.08);}
  .btn.primary {background: linear-gradient(135deg, #5d8ff0, #8a74ea); border-color: transparent; color: #fff !important;}
  .btn.primary:hover {box-shadow: 0 12px 30px rgba(110,130,240,0.35);}
  .btn .arr {transition: transform .25s var(--ease); opacity: .8;}
  .btn:hover .arr {transform: translate(2px,-2px);}

  /* ---------- section headings ---------- */
  .section {margin: 2.4rem 0 1rem;}
  .section h2 {font-size: 1.45rem !important; font-weight: 700 !important; margin: 0 !important; padding: 0 !important;
               display: inline-flex; align-items: center; gap: 12px; color: var(--text);}
  .section h2::before {content: ""; width: 4px; height: 1.15em; border-radius: 4px;
                       background: linear-gradient(180deg, #8ab4f8, #b39cf5);}
  .section-sub {color: var(--muted); margin: 0.35rem 0 0 16px; font-size: 0.92rem;}

  /* ---------- tags ---------- */
  .tag {display: inline-block; padding: 3px 11px; margin: 0 6px 6px 0; border-radius: 999px;
        background: rgba(255,255,255,0.04); border: 1px solid #33373e; color: #c5cad3; font-size: 0.76rem;}

  /* ---------- cards: one look for project cards, skill cards and bordered blocks ---------- */
  div[class*="st-key-pcard"], div[class*="st-key-card"] {
    position: relative; isolation: isolate;
    background: linear-gradient(160deg, rgba(36,38,44,0.92) 0%, rgba(25,26,30,0.92) 60%, rgba(23,24,28,0.92) 100%) !important;
    border: 1px solid var(--line) !important; border-radius: 20px !important; padding: 24px 26px !important;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.04), 0 14px 34px rgba(0,0,0,0.28);
    transition: transform .3s var(--ease), box-shadow .3s var(--ease), border-color .3s var(--ease);}
  div[class*="st-key-pcard"]::before, div[class*="st-key-card"]::before {
    /* gradient edge that fades in on hover */
    content: ""; position: absolute; inset: -1px; border-radius: 21px; padding: 1px; z-index: -1;
    background: linear-gradient(135deg, rgba(138,180,248,0.75), rgba(179,156,245,0.45) 45%, rgba(0,168,136,0.4));
    -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    -webkit-mask-composite: xor; mask-composite: exclude; opacity: 0; transition: opacity .3s var(--ease);}
  div[class*="st-key-pcard"]:hover, div[class*="st-key-card"]:hover {
    transform: translateY(-4px); border-color: transparent !important;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.05), 0 22px 48px rgba(0,0,0,0.42), 0 0 40px rgba(138,180,248,0.07);}
  div[class*="st-key-pcard"]:hover::before, div[class*="st-key-card"]:hover::before {opacity: 1;}
  div[class*="st-key-card-skill"]:hover {transform: translateY(-2px);}

  /* equal-height cards in a row, call-to-action pinned to the bottom */
  [data-testid="stColumn"]:has([class*="st-key-pcard"]) > div,
  [data-testid="stColumn"]:has([class*="st-key-card-skill"]) > div,
  [data-testid="stColumn"]:has([class*="st-key-pcard"]) > div > [data-testid="stLayoutWrapper"],
  [data-testid="stColumn"]:has([class*="st-key-card-skill"]) > div > [data-testid="stLayoutWrapper"],
  div[class*="st-key-pcard"], div[class*="st-key-card-skill"] {height: 100%;}
  div[class*="st-key-pcard"] > [data-testid="stElementContainer"]:last-child {margin-top: auto;}

  /* project card content */
  .pcard-kicker {font-size: 0.72rem; letter-spacing: 0.14em; text-transform: uppercase; color: var(--muted); font-weight: 600;}
  .pcard-title {font-size: 1.35rem !important; font-weight: 700 !important; line-height: 1.25 !important;
                margin: 0.35rem 0 0.8rem !important; padding: 0 !important; color: var(--text);}
  .pcard-blurb {color: #b6bbc4; line-height: 1.6; margin: 0.6rem 0 1rem;}
  .mini-row {display: grid; grid-template-columns: 1fr 1fr; gap: 12px;}
  .mini {display: flex; flex-direction: column; gap: 2px; padding: 12px 14px; border-radius: 14px;
         background: rgba(10,11,13,0.45); border: 1px solid #2a2d33;}
  .mini-label {font-size: 0.76rem; color: var(--muted);}
  .mini-value {font-size: 1.45rem; font-weight: 650; letter-spacing: -0.02em; color: var(--text);}
  .mini-note {font-size: 0.74rem; color: var(--muted);}
  .mini-note.good {color: #6fd69a;} .mini-note.bad {color: #f08a8a;}

  /* the whole project card is the link: stretch the page link over it */
  div[class*="st-key-pcard"] [data-testid="stElementContainer"],
  div[class*="st-key-pcard"] [data-testid="stPageLink"],
  div[class*="st-key-pcard"] [data-testid="stPageLink"] > div {position: static !important;}
  div[class*="st-key-pcard"] [data-testid="stPageLink"] a {
    margin-top: 2px; padding: 0 !important; background: transparent !important; position: static !important;}
  div[class*="st-key-pcard"] [data-testid="stPageLink"] a::after {
    content: ""; position: absolute; inset: 0; border-radius: 20px; z-index: 3; cursor: pointer;}
  div[class*="st-key-pcard"] [data-testid="stPageLink"] a p,
  div[class*="st-key-pcard"] [data-testid="stPageLink"] a span {color: var(--accent) !important; font-weight: 600;}
  div[class*="st-key-pcard"] [data-testid="stPageLink"] a span[data-testid="stIconMaterial"] {
    transition: transform .3s var(--ease);}
  div[class*="st-key-pcard"]:hover [data-testid="stPageLink"] a span[data-testid="stIconMaterial"] {transform: translateX(4px);}

  /* ---------- metric tiles ---------- */
  [data-testid="stMetric"] {
    height: 100%; background: linear-gradient(160deg, #202227 0%, #1a1b1f 100%);
    border: 1px solid var(--line); border-radius: 16px; padding: 14px 18px 12px;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.03); transition: border-color .25s var(--ease), transform .25s var(--ease);}
  [data-testid="stMetric"]:hover {border-color: var(--line-2); transform: translateY(-2px);}
  [data-testid="stMetricValue"] {font-size: 1.55rem; font-weight: 650; letter-spacing: -0.02em;}
  [data-testid="stMetricLabel"] p {color: var(--muted); font-size: 0.8rem;}
  [data-testid="stColumn"]:has(> div > div > [data-testid="stElementContainer"] [data-testid="stMetric"]) {display: flex;}

  /* ---------- chart panels ---------- */
  [data-testid="stPlotlyChart"] {
    background: linear-gradient(170deg, #1f2125 0%, #1a1b1f 100%);
    border: 1px solid var(--line); border-radius: 18px; overflow: hidden;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.03); transition: border-color .3s var(--ease);}
  [data-testid="stPlotlyChart"]:hover {border-color: var(--line-2);}

  /* ---------- tabs ---------- */
  [data-baseweb="tab-list"] {gap: 4px; border-bottom: 1px solid var(--line); margin-bottom: 0.6rem;}
  [data-baseweb="tab"] {padding: 9px 16px !important; border-radius: 10px 10px 0 0;
                        transition: background .25s var(--ease), color .25s var(--ease);}
  [data-baseweb="tab"]:hover {background: rgba(255,255,255,0.03);}
  [data-baseweb="tab"][aria-selected="true"] {background: linear-gradient(180deg, rgba(138,180,248,0.10), rgba(138,180,248,0.02));}
  [data-baseweb="tab-highlight"] {background: linear-gradient(90deg, #8ab4f8, #b39cf5) !important; transition: all .35s var(--ease) !important;}
  [data-baseweb="tab-panel"] > div {animation: rise .45s var(--ease) both;}

  /* ---------- widgets, expanders, alerts ---------- */
  [data-testid="stExpander"] details {border-radius: 14px !important; border-color: var(--line) !important;
                                      background: rgba(255,255,255,0.015); transition: border-color .25s var(--ease);}
  [data-testid="stExpander"] details:hover {border-color: var(--line-2) !important;}
  [data-testid="stAlert"] > div {border-radius: 14px !important;}
  [data-baseweb="select"] > div, [data-baseweb="input"] {transition: border-color .25s var(--ease), box-shadow .25s var(--ease);}
  [data-testid="stSidebarNavLink"] {border-radius: 10px; transition: background .2s var(--ease);}
  [data-testid="stDataFrame"] {border-radius: 14px; overflow: hidden;}
  a {transition: color .2s var(--ease);}
  hr {border-color: var(--line);}

  /* ---------- status badge ---------- */
  .status {display: inline-flex; align-items: center; gap: 8px; padding: 4px 12px; border-radius: 999px;
           background: linear-gradient(180deg, rgba(61,220,132,0.12), rgba(61,220,132,0.05));
           border: 1px solid rgba(61,220,132,0.28); color: #9fe0b0; font-size: 0.78rem;}
  .status .dot {width: 7px; height: 7px; border-radius: 50%; background: #3ddc84;
                box-shadow: 0 0 0 3px rgba(61,220,132,0.18); animation: pulse 2.4s ease-in-out infinite;}
  @keyframes pulse {50% {box-shadow: 0 0 0 6px rgba(61,220,132,0.04);}}

  /* sidebar profile block */
  .side-profile {display: flex; align-items: center; gap: 12px; margin: 4px 0 10px;}
  .side-profile b {display: block; font-size: 0.92rem;}
  .side-profile small {color: var(--muted); font-size: 0.76rem; line-height: 1.35; display: block;}
  .side-links a {color: var(--accent) !important; text-decoration: none; font-size: 0.85rem; margin-right: 10px;}
  .side-links a:hover {color: #fff !important;}
</style>
"""
