#!/usr/bin/env python3
"""Generate a SYNTHETIC Google Ads export so the analysis script can be tested.

This file deliberately produces fake data. It has nothing to do with the Elokencia
account, and its totals do not match the published results. The filename says
SYNTHETIC so it can never be mistaken for a real export.
"""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 20260520
DAYS = 18  # 20 May to 6 June, both included
START = date(2026, 5, 20)

CAMPAIGNS = [
    # name, base impressions, base CTR
    ("Search - Category", 2600, 0.041),
    ("Search - Competitor", 1100, 0.028),
    ("Search - Brand", 700, 0.062),
]


def main() -> None:
    random.seed(SEED)
    rows = []
    for i in range(DAYS):
        day = START + timedelta(days=i)
        for name, base_imp, base_ctr in CAMPAIGNS:
            impressions = int(base_imp * random.uniform(0.75, 1.25))
            ctr = max(0.005, base_ctr * random.uniform(0.8, 1.2))
            clicks = int(round(impressions * ctr))
            cpc = round(random.uniform(0.14, 0.26), 2)
            rows.append(
                {
                    "Date": day.isoformat(),
                    "Campaign": name,
                    "Impressions": impressions,
                    "Clicks": clicks,
                    "Cost": round(clicks * cpc, 2),
                }
            )

    target = Path(__file__).resolve().parents[1] / "data" / "sample_google_ads_export_SYNTHETIC.csv"
    target.parent.mkdir(exist_ok=True)
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} synthetic rows to {target}")


if __name__ == "__main__":
    main()
