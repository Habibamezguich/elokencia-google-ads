# Google Ads analysis: the Elokencia campaign

[![tests](https://github.com/Habibamezguich/elokencia-google-ads/actions/workflows/tests.yml/badge.svg)](https://github.com/Habibamezguich/elokencia-google-ads/actions/workflows/tests.yml)

A campaign I ran for **Elokencia**, an AI meeting platform, and a small Python tool that reads a Google Ads export.

| Impressions | Clicks | Click-through rate | Cost per click | Campaigns |
|:---:|:---:|:---:|:---:|:---:|
| **79,700** | **3,090** | **3.87%** | **$0.19** | **3** |

*20 May to 6 June 2026. Source: Google Ads account.*

![Daily impressions, clicks and click-through rate during the campaign](assets/elokencia-google-ads-daily-trend.webp)

## The campaign

- **Goal:** get founders and managers to start a free trial.
- **Structure:** three campaigns in one account, compared side by side.
- **Landing page:** I created it alone with React and Node.js: one promise, an explainer video, an interactive demo and a trial button. [See it](https://elokencia.com).
- **Reading:** day by day, because a total hides the swings you can see in the chart.

At $0.19 a click, traffic was cheap enough to experiment with. But a click is not a customer: cost per trial is the number that decides whether to spend more. Trial figures belong to the company, so they are not published here.

More on the method: [campaign setup](docs/campaign-setup.md). The full story: [my portfolio](https://habiba-mezguich-portfolio.pages.dev/#google-ads).

## The tool

```bash
pip install -r requirements.txt

# try it with the sample
python scripts/analyse.py data/sample_google_ads_export_SYNTHETIC.csv

# or with your own export
python scripts/analyse.py my-export.csv
```

It prints the totals, compares the campaigns, lists every day and saves a chart in `output/`:

```text
                                 Impressions    Clicks       CTR      CPC       Cost
------------------------------------------------------------------------------------
ALL CAMPAIGNS                         77,910     3,191     4.10%     0.20     650.13
------------------------------------------------------------------------------------
Search - Category                     46,031     1,858     4.04%     0.20     368.67
Search - Brand                        13,310       827     6.21%     0.22     179.28
Search - Competitor                   18,569       506     2.72%     0.20     102.18
```

> These lines come from the **sample file, which is invented** so that anyone can run the tool. They are not Elokencia's results.

Your file needs a date, campaign, impressions, clicks and cost column. A CSV downloaded from Google Ads works as it is: names like `Day`, `Impr.` and `Cost (USD)`, title lines and total rows are handled. Dates can be `2026-06-01` or `01/06/2026` (day first).

To run the tests: `pip install -r requirements-dev.txt`, then `python -m pytest`.

## Licence

The code is under the [MIT licence](LICENSE). The case study text and the campaign chart in `assets/` remain © Habiba Mezguich.
