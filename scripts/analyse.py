#!/usr/bin/env python3
"""Summarise a Google Ads export: totals, CTR, CPC and a campaign comparison.

Usage:
    python scripts/analyse.py data/google-ads-export.csv
    python scripts/analyse.py export.csv --out output/

Expected columns: Date, Campaign, Impressions, Clicks, Cost.
Google Ads' own names ("Day", "Impr.", "Cost (USD)") work too, and so do the title
lines and "Total" rows that Google Ads adds to a downloaded report.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pandas as pd

REQUIRED = ("date", "campaign", "impressions", "clicks", "cost")
ALIASES = {"day": "date", "impr": "impressions"}


def column_name(raw: str) -> str:
    """'Cost (USD)' -> 'cost', 'Impr.' -> 'impressions', 'Day' -> 'date'."""
    name = re.sub(r"\(.*?\)", "", str(raw)).strip().strip(".").lower()
    name = re.sub(r"\s+", "_", name)
    return ALIASES.get(name, name)


def header_line(path: Path) -> int:
    """Google Ads puts a title and a date range above the table. Find the real header."""
    with path.open(encoding="utf-8-sig") as handle:
        for number, line in enumerate(handle):
            cells = {column_name(cell.strip().strip('"')) for cell in line.split(",")}
            if {"campaign", "clicks"} <= cells:
                return number
    return 0


def parse_dates(raw: pd.Series) -> pd.Series:
    """ISO dates first (2026-06-01), then day-first ones (01/06/2026)."""
    text = raw.astype(str).str.strip()
    iso = pd.to_datetime(text, format="%Y-%m-%d", errors="coerce")
    return iso.fillna(pd.to_datetime(text, format="%d/%m/%Y", errors="coerce"))


def load(path: Path) -> pd.DataFrame:
    """Read an export and normalise it into a predictable shape."""
    df = pd.read_csv(path, skiprows=header_line(path), encoding="utf-8-sig")
    df.columns = [column_name(c) for c in df.columns]

    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise SystemExit(
            f"Missing column(s): {', '.join(missing)}\n"
            f"Found: {', '.join(df.columns)}"
        )

    df["date"] = parse_dates(df["date"])
    if df["date"].isna().all():
        raise SystemExit("No parseable dates found in the 'Date' column.")

    for col in ("impressions", "clicks", "cost"):
        cleaned = (
            df[col].astype(str).str.replace(r"[^0-9.\-]", "", regex=True).replace("", "0")
        )
        df[col] = pd.to_numeric(cleaned, errors="coerce").fillna(0.0)

    df["campaign"] = df["campaign"].fillna("(not set)").astype(str)
    return df.dropna(subset=["date"])


def aggregate(frame: pd.DataFrame) -> dict[str, float]:
    """Turn raw counts into the derived metrics that matter."""
    impressions = float(frame["impressions"].sum())
    clicks = float(frame["clicks"].sum())
    cost = float(frame["cost"].sum())
    return {
        "impressions": impressions,
        "clicks": clicks,
        "cost": cost,
        "ctr_%": clicks / impressions * 100 if impressions else 0.0,
        "cpc": cost / clicks if clicks else 0.0,
        "cost_per_1k_clicks": cost / clicks * 1000 if clicks else 0.0,
    }


def table(frame: pd.DataFrame, key) -> pd.DataFrame:
    """One row of metrics per group. Avoids groupby.apply, which changed across versions."""
    rows = {name: aggregate(group) for name, group in frame.groupby(key)}
    return pd.DataFrame.from_dict(rows, orient="index")


def header() -> str:
    return (
        f"{'':<32}{'Impressions':>12}{'Clicks':>10}{'CTR':>10}{'CPC':>9}{'Cost':>11}"
    )


def format_row(label: str, row) -> str:
    return (
        f"{label[:32]:<32}"
        f"{row['impressions']:>12,.0f}"
        f"{row['clicks']:>10,.0f}"
        f"{row['ctr_%']:>9.2f}%"
        f"{row['cpc']:>9.2f}"
        f"{row['cost']:>11,.2f}"
    )


def print_report(df: pd.DataFrame) -> None:
    overall = aggregate(df)
    by_campaign = table(df, "campaign").sort_values("clicks", ascending=False)

    print()
    print(header())
    print("-" * 96)
    print(format_row("ALL CAMPAIGNS", overall))
    print("-" * 96)
    for name, row in by_campaign.iterrows():
        print(format_row(str(name), row))
    print()

    days = df["date"].dt.date.nunique()
    print(f"Period: {df['date'].min():%d %b %Y} to {df['date'].max():%d %b %Y} ({days} days)")
    print(f"Campaigns: {len(by_campaign)}")
    if overall["clicks"]:
        print(
            f"1 in {overall['impressions'] / overall['clicks']:.0f} impressions produced a click"
        )
        print(
            f"${overall['cost_per_1k_clicks']:,.0f} buys 1,000 clicks "
            f"at ${overall['cpc']:.2f} per click"
        )
    print()

    daily = table(df, df["date"].dt.date)
    print("Daily trend")
    print(header())
    print("-" * 96)
    for day, row in daily.iterrows():
        print(format_row(str(day), row))
    print()


def write_chart(df: pd.DataFrame, out_dir: Path) -> None:
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed - skipping chart (pip install matplotlib)")
        return

    daily = table(df, df["date"].dt.date)
    dates = list(daily.index)

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(11, 6), sharex=True, gridspec_kw={"height_ratios": [2, 1]}
    )

    ax1.bar(dates, daily["clicks"], color="#3b6ea5")
    ax1.set_ylabel("Clicks")
    ax1.set_title("Google Ads daily performance", loc="left", fontweight="bold")

    twin = ax1.twinx()
    twin.plot(dates, daily["impressions"], color="#c9a227", linewidth=1.8)
    twin.set_ylabel("Impressions")

    ax2.plot(dates, daily["ctr_%"], color="#b03a2e", linewidth=2)
    ax2.set_ylabel("CTR (%)")
    ax2.set_xlabel("Date")

    for ax in (ax1, ax2):
        ax.grid(axis="y", alpha=0.25)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)

    fig.autofmt_xdate()
    fig.tight_layout()

    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "daily-performance.png"
    fig.savefig(target, dpi=140)
    plt.close(fig)
    print(f"Chart written to {target}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Summarise a Google Ads CSV export.")
    parser.add_argument("csv", type=Path, help="Google Ads export (.csv)")
    parser.add_argument(
        "--out", type=Path, default=Path("output"), help="output directory for the chart"
    )
    parser.add_argument("--no-chart", action="store_true", help="skip the chart")
    args = parser.parse_args()

    if not args.csv.exists():
        print(f"File not found: {args.csv}", file=sys.stderr)
        return 1

    df = load(args.csv)
    print_report(df)
    if not args.no_chart:
        write_chart(df, args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
