"""
Refresh data/india_ember.csv from Ember's full yearly file.

The full global file is ~16 MB; the app only needs India's rows, so this keeps the repo small.

Usage:
    python scripts/extract_ember_india.py path/to/release_generation_yearly_global.csv
"""
import sys
from pathlib import Path

import pandas as pd

KEEP = ["Year", "Electricity source", "Is aggregated source", "Generation (TWh)",
        "Share of generation (%)", "Capacity (GW)", "Emissions (MtCO2e)",
        "Emissions intensity (gCO2e/kWh)"]

src = sys.argv[1] if len(sys.argv) > 1 else "release_generation_yearly_global.csv"
out = Path(__file__).resolve().parent.parent / "data" / "india_ember.csv"
df = pd.read_csv(src)
india = df[df["Area"] == "India"][KEEP]
india.to_csv(out, index=False)
print(f"Wrote {len(india)} rows ({india.Year.min()}-{india.Year.max()}) to {out}")
