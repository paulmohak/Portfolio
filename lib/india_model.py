"""
India 2030 least-cost / least-emissions generation model (version 1.1), packaged for the app.

Same model as india_mix.py, with every assumption passed in through `Settings`
so the dashboard can change them live:

  Decisions   new capacity by source (GW), generation by source (TWh) in 2030
  Constraints generation = demand - net imports
              generation <= capacity x capacity factor x 8.76
              capacity   = end-2025 fleet - retirements + new builds, new <= build limit
              firm capacity (capacity x credit) >= non-solar peak x (1 + reserve margin)
              emissions  <= cap   (swept from the least-cost level down to the minimum)
  Objective   least yearly cost: annualised capex of new builds + fixed O&M + running cost

Costs are placeholders: they shape the cost curve, not the least-emission mix.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linprog

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
EMBER_INDIA_CSV = DATA_DIR / "india_ember.csv"
BASE_YEAR, TARGET = 2025, 2030

# capex $/kW | fom $/kW-yr | vom $/MWh | life yrs   <- PLACEHOLDER costs
# max_cf: cap on capacity factor (None = use the recent actual, for weather/water-limited sources)
# firm:   share of capacity counted at the evening/night peak
TECH = pd.DataFrame([
    # source             capex  fom  vom  life  max_cf  firm
    ("Coal",              1200,  30,  35,  30,   0.85,  0.85),
    ("Gas",                700,  20,  90,  25,   0.25,  0.45),
    ("Nuclear",           2800, 100,  10,  40,   0.80,  0.90),
    ("Hydro",             2200,  40,   0,  50,   None,  0.60),
    ("Bioenergy",         1500,  50,  40,  25,   None,  0.50),
    ("Solar",              550,  10,   0,  25,   None,  0.00),
    ("Wind",              1100,  25,   0,  25,   None,  0.15),
    ("Other fossil",         0,  20,  80,  30,   None,  0.30),
    ("Other Renewables",     0,  30,   0,  25,   None,  0.20),
    ("Pumped Storage",    1300,  20,   0,  50,   0.00,  0.90),
    ("Battery",            900,  20,   0,  15,   0.00,  0.70),
], columns=["source", "capex", "fom", "vom", "life", "max_cf", "firm"]).set_index("source")

# New capacity allowed by end-2030, GW, with the evidence for each number
BUILD_LIMITS = {
    "pipeline": {
        "Solar": 225, "Wind": 40, "Coal": 40.9, "Nuclear": 6.6, "Hydro": 12.7,
        "Pumped Storage": 11.6, "Battery": 38.8, "Bioenergy": 2, "Gas": 0,
    },
    "recent_pace": {
        "Solar": 185, "Wind": 31.5, "Coal": 40.9, "Nuclear": 3.2, "Hydro": 6.0,
        "Pumped Storage": 6.5, "Battery": 10.7, "Bioenergy": 1, "Gas": 0,
    },
}
LIMIT_NOTES = {
    "Solar": ("~45 GW/yr: 2026 pace (CEA: 140.6 GW Jan-26 → 174.5 GW Oct-26)",
              "37 GW/yr: CY2025 record held for 5 years"),
    "Wind": ("~8 GW/yr: National Electricity Plan pace; 28 GW under implementation",
             "6.3 GW/yr: CY2025 record held"),
    "Coal": ("All thermal under construction (CEA)", "Under construction either way"),
    "Nuclear": ("All reactors under construction", "Only near-complete units"),
    "Hydro": ("All hydro under construction", "About half, given chronic delays"),
    "Pumped Storage": ("To CEA's FY2030 target of 18.98 GW", "About half the 13.1 GW under construction"),
    "Battery": ("To CEA's FY2030 target of 41.65 GW", "Only the 10.7 GW under construction"),
    "Bioenergy": ("Small additions", "Small additions"),
    "Gas": ("No new gas capacity planned through 2032", "No new gas capacity planned"),
}
SCENARIO_LABELS = {"pipeline": "Pipeline delivered", "recent_pace": "Recent build pace"}
GAS_MAX_CF = {"pipeline": 0.25, "recent_pace": 0.19}

# Ember counts captive (industrial) plants; the grid peak does not, so they get no firm credit.
CAPTIVE_GW_NOT_FIRM = {"Coal": 250.65 - 227.83, "Gas": 26.62 - 20.12, "Other fossil": 19.32 - 0.59}
CF_YEARS = 3
FALLBACK_EF = {"Coal": 908, "Gas": 693, "Other fossil": 658, "Bioenergy": 216,
               "Hydro": 24, "Nuclear": 12, "Solar": 48, "Wind": 11,
               "Other Renewables": 38, "Pumped Storage": 0, "Battery": 0}
NON_FOSSIL = {"Hydro", "Nuclear", "Bioenergy", "Solar", "Wind", "Other Renewables"}


@dataclass
class Settings:
    scenario: str = "pipeline"
    demand_twh: float = 2820
    peak_gw: float = 345
    non_solar_peak_share: float = 0.90
    reserve_margin: float = 0.10
    discount_rate: float = 0.09
    shortfall_cost: float = 1000      # $/kW-yr penalty that flags (rather than forbids) shortfalls
    n_caps: int = 10
    limit_overrides: dict = field(default_factory=dict)

    def limits(self) -> dict:
        lim = copy.deepcopy(BUILD_LIMITS[self.scenario])
        lim.update(self.limit_overrides)
        return lim

    def firm_need(self) -> float:
        return self.peak_gw * self.non_solar_peak_share * (1 + self.reserve_margin)


# ---------------------------------------------------------------- data
def load_india(path: Path = EMBER_INDIA_CSV) -> pd.DataFrame:
    return pd.read_csv(path)


def load_fleet(df: pd.DataFrame, year: int = BASE_YEAR):
    """India's end-2025 fleet: capacity, generation, capacity factor, emissions factor."""
    gen_col, cap_col, em_col = "Generation (TWh)", "Capacity (GW)", "Emissions (MtCO2e)"
    not_sources = {"demand", "net imports", "total generation"}

    def rows(y):
        d = df[(df["Year"] == y) & (df["Is aggregated source"] == False)]
        d = d[~d["Electricity source"].str.lower().isin(not_sources)]
        return d.set_index("Electricity source")

    def cf_for(y):
        now_, prev_ = rows(y), rows(y - 1)
        avg = (now_[cap_col] + prev_[cap_col].reindex(now_.index).fillna(now_[cap_col])) / 2
        return now_[gen_col] / (avg * 8.76)

    now = rows(year)
    by = df[df["Year"] == year].set_index(df[df["Year"] == year]["Electricity source"].str.lower())
    demand = float(by.loc["demand", gen_col])
    imports = float(by.loc["net imports", gen_col]) if "net imports" in by.index else 0.0

    fleet = now[[gen_col, cap_col]].fillna(0.0)
    fleet.columns = ["gen_twh", "cap_gw"]
    fleet["cf"] = pd.concat([cf_for(y) for y in range(year - CF_YEARS + 1, year + 1)],
                            axis=1).mean(axis=1).reindex(fleet.index).fillna(0.0)
    fleet["ef"] = np.where(fleet.gen_twh > 0, now[em_col].fillna(0) / fleet.gen_twh * 1000, np.nan)
    fleet["ef"] = fleet["ef"].fillna(pd.Series(FALLBACK_EF))
    return fleet, demand, imports


# ---------------------------------------------------------------- LP helper
class LP:
    """Named variables and constraints on top of scipy.optimize.linprog."""

    def __init__(self):
        self.names, self.bounds = [], []
        self.ub_rows, self.ub_rhs, self.eq_rows, self.eq_rhs = [], [], [], []

    def var(self, name, lo=0.0, hi=None):
        self.names.append(name)
        self.bounds.append((lo, hi))
        return name

    def le(self, terms, rhs):
        self.ub_rows.append(terms)
        self.ub_rhs.append(rhs)

    def eq(self, terms, rhs):
        self.eq_rows.append(terms)
        self.eq_rhs.append(rhs)

    def _matrix(self, rows):
        idx = {n: i for i, n in enumerate(self.names)}
        m = np.zeros((len(rows), len(self.names)))
        for r, terms in enumerate(rows):
            for name, coef in terms.items():
                m[r, idx[name]] += coef
        return m

    def solve(self, objective):
        idx = {n: i for i, n in enumerate(self.names)}
        c = np.zeros(len(self.names))
        for name, coef in objective.items():
            c[idx[name]] += coef
        res = linprog(c, A_ub=self._matrix(self.ub_rows) if self.ub_rows else None,
                      b_ub=self.ub_rhs or None,
                      A_eq=self._matrix(self.eq_rows) if self.eq_rows else None,
                      b_eq=self.eq_rhs or None, bounds=self.bounds, method="highs")
        return dict(zip(self.names, res.x)) if res.status == 0 else None


def crf(rate, years):
    """Capital recovery factor: turns an upfront cost into an equal yearly payment."""
    return rate * (1 + rate) ** years / ((1 + rate) ** years - 1) if years > 0 else 0.0


def _evaluate(sol, expr):
    return sum(sol[k] * v for k, v in expr.items() if not k.startswith("_")) + expr.get("_fixed", 0.0)


def _build(fleet, s: Settings, gen_needed):
    limits = s.limits()
    lp = LP()
    cost, emis, firm, info = {"_fixed": 0.0}, {}, {"_const": 0.0}, {}
    sources = list(dict.fromkeys(list(fleet.index) + list(TECH.index)))
    for src in sources:
        t = TECH.loc[src] if src in TECH.index else pd.Series(
            dict(capex=0, fom=0, vom=50, life=0, max_cf=None, firm=0.5))
        existing = float(fleet.cap_gw.get(src, 0.0))
        max_cf = GAS_MAX_CF[s.scenario] if src == "Gas" else (
            t.max_cf if pd.notna(t.max_cf) else fleet.cf.get(src, 0.0))
        ef = fleet.ef.get(src, FALLBACK_EF.get(src, 0.0))
        info[src] = dict(existing=existing, max_cf=max_cf, ef=ef)

        new = lp.var(f"new_{src}", 0, float(limits.get(src, 0.0)))
        gen = lp.var(f"gen_{src}", 0, None)
        lp.le({gen: 1, new: -max_cf * 8.76}, existing * max_cf * 8.76)

        cost[new] = (t.capex * crf(s.discount_rate, t.life) + t.fom) / 1000
        cost[gen] = t.vom / 1000
        cost["_fixed"] += existing * t.fom / 1000
        emis[gen] = ef / 1000
        firm[new] = float(t.firm)
        firm["_const"] += max(existing - CAPTIVE_GW_NOT_FIRM.get(src, 0.0), 0.0) * float(t.firm)

    lp.eq({f"gen_{src}": 1 for src in sources}, gen_needed)
    short = lp.var("firm_shortfall_gw", 0, None)
    terms = {k: -v for k, v in firm.items() if k != "_const"}
    terms[short] = -1
    lp.le(terms, firm["_const"] - s.firm_need())
    cost[short] = s.shortfall_cost / 1000
    return lp, cost, emis, sources, info


def run(fleet, imports, s: Settings):
    """Sweep the emissions cap. Returns frontier table, least-emission mix table, summary dict."""
    gen_needed = s.demand_twh - imports
    lp, cost, emis, sources, info = _build(fleet, s, gen_needed)
    obj = {k: v for k, v in cost.items() if not k.startswith("_")}
    least_cost, least_emis = lp.solve(obj), lp.solve(emis)
    if least_cost is None or least_emis is None:
        return None
    e_hi, e_lo = _evaluate(least_cost, emis), _evaluate(least_emis, emis)

    rows, mixes = [], []
    n_ub = len(lp.ub_rows)
    for cap in np.linspace(e_hi, e_lo * 1.0005, s.n_caps):
        lp.ub_rows, lp.ub_rhs = lp.ub_rows[:n_ub], lp.ub_rhs[:n_ub]
        lp.le(emis, cap)
        sol = lp.solve(obj)
        if sol is None:
            continue
        rows.append(dict(scenario=s.scenario, emissions_mt=_evaluate(sol, emis),
                         cost_bn_usd=_evaluate(sol, cost) - sol["firm_shortfall_gw"] * s.shortfall_cost / 1000,
                         firm_shortfall_gw=sol["firm_shortfall_gw"],
                         **{f"new_gw_{src}": sol[f"new_{src}"] for src in sources}))
        mixes.append(sol)
    best = mixes[-1]

    mix = []
    total_gen = sum(best[f"gen_{src}"] for src in sources)
    for src in sources:
        new, gen = best[f"new_{src}"], best[f"gen_{src}"]
        cap = info[src]["existing"] + new
        if cap < 0.05 and gen < 0.05:
            continue
        mix.append(dict(source=src, cap_2025_gw=info[src]["existing"], new_gw=new,
                        new_gw_per_yr=new / (TARGET - BASE_YEAR), cap_2030_gw=cap, gen_twh=gen,
                        share_pct=gen / total_gen * 100,
                        cf_pct=gen / (cap * 8.76) * 100 if cap > 0 else np.nan,
                        emissions_mt=gen * info[src]["ef"] / 1000))
    mix = pd.DataFrame(mix).set_index("source")
    e = mix.emissions_mt.sum()
    summary = dict(emissions_mt=e, intensity=e / gen_needed * 1000,
                   firm_shortfall_gw=best["firm_shortfall_gw"],
                   non_fossil_gw=mix.loc[mix.index.isin(NON_FOSSIL), "cap_2030_gw"].sum(),
                   gen_needed=gen_needed, firm_need=s.firm_need(),
                   coal_share=mix.share_pct.get("Coal", 0.0))
    return pd.DataFrame(rows), mix, summary
