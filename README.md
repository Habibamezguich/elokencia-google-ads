# Elokencia — Google Ads campaign analysis

Paid acquisition work for **Elokencia**, an AI meeting platform. The campaign had one job:
get founders and managers to try the product.

This repo pairs the published case study with a small, reusable toolkit for analysing a
Google Ads export — so the numbers can be re-derived from raw data rather than just quoted.

## At a glance

| | |
|---|---|
| **Goal** | Trial starts |
| **Audience** | Founders and managers |
| **Channel** | Google Ads — 3 campaigns, one account |
| **Destination** | `elokencia.com` landing page |
| **Reporting period** | 20 May – 6 June 2026 |
| **Spend** | ~$590 |

## Results

| Metric | Value |
|---|---|
| Impressions | 79,700 |
| Clicks | 3,090 |
| Click-through rate | 3.87% |
| Average cost per click | $0.19 |
| Cost per 1,000 clicks | ~$190 |

Two ways to read the same numbers:

- **1 in 26** people who saw an ad clicked through it.
- **$190** bought 1,000 visits to the landing page, at $0.19 per visit.

![Daily impressions, clicks and CTR](assets/elokencia-google-ads-daily-trend.webp)

*Daily impressions, clicks and click-through rate across the reporting period.
Source: Google Ads account.*

## What I did

1. **Defined the success event first.** The campaign was judged on trial starts, not on
   impressions or clicks, so the creative and landing page were built to drive one action.
2. **Structured the account into three campaigns**, tracked side by side in a single
   account, so performance could be compared at campaign level rather than as one blended
   figure.
3. **Built the destination with the development team** — a clear promise, an explainer
   video, an interactive demo and a trial invitation. The ad's job ends at the click; this
   page carries the conversion.
4. **Reviewed the daily trend across the full period** rather than reading a single
   end-of-month total, because averages hide the day-to-day volatility visible in the chart.

## Reading the numbers properly

A 3.87% CTR is a healthy click signal, but clicks are an intermediate metric. The honest
framing is:

- The top of the funnel worked: at $0.19 a click, traffic was cheap enough to experiment with.
- The bottom of the funnel is where the money is made or lost. Cost per trial start, not
  cost per click, is the number that decides whether the channel scales.

That distinction is why this repo separates **traffic metrics** (impressions, clicks, CTR,
CPC) from **outcome metrics** (trial starts, cost per trial).

## Repository contents

```
.
├── assets/     published daily-trend chart
├── data/       sample export + generator (see Data notes)
├── docs/       campaign setup and methodology
└── scripts/    analysis toolkit
```

## Running the analysis

```bash
pip install -r requirements.txt

# with your own export
python scripts/analyse.py data/google-ads-export.csv

# or with the included synthetic sample
python scripts/generate_sample.py
python scripts/analyse.py data/sample_google_ads_export_SYNTHETIC.csv
```

Expected columns in the export: `Date`, `Campaign`, `Impressions`, `Clicks`, `Cost`.
Column names are normalised, so `Cost (USD)` or `cost` both work.

The script prints an account summary, a campaign comparison and a daily table, and writes
a chart to `output/`.

## Data notes

- The headline figures above are account-level totals from the live Google Ads account for
  the reporting period, as published in the case study.
- **Trial and conversion counts are not included in this repo.** They are the most
  commercially sensitive numbers, and publishing them without the client's agreement would
  not be appropriate.
- `data/sample_google_ads_export_SYNTHETIC.csv` is **generated**, not real. It exists so the
  script can be run and tested without the client's data. Its totals do not describe this
  account.
- The chart's x-axis runs to 7 June while the source caption states 20 May – 6 June 2026.
  The caption is treated as the reporting period.

## Licence

Code is MIT. The case study text and the chart remain © Habiba Mezguich.
