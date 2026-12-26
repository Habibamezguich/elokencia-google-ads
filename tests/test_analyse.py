"""Run with: python -m pytest"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import analyse  # noqa: E402


def export(tmp_path, text):
    path = tmp_path / "export.csv"
    path.write_text(text, encoding="utf-8")
    return path


def test_metrics_are_computed_from_totals(tmp_path):
    df = analyse.load(export(tmp_path, "Date,Campaign,Impressions,Clicks,Cost\n2026-05-20,A,1000,50,10\n2026-05-21,B,3000,50,10\n"))
    total = analyse.aggregate(df)
    assert total["ctr_%"] == pytest.approx(2.5)
    assert total["cpc"] == pytest.approx(0.20)
    assert total["cost_per_1k_clicks"] == pytest.approx(200)


def test_a_raw_google_ads_download_loads_as_it_is(tmp_path):
    df = analyse.load(export(tmp_path, 'Campaign report\n"May 20, 2026 - May 21, 2026"\nDay,Campaign,Impr.,Clicks,Cost (USD)\n2026-05-20,A,"1,200",48,9.12\nTotal: Account, --,"1,200",48,9.12\n'))
    assert len(df) == 1
    assert df["impressions"].sum() == 1200
    assert df["cost"].sum() == pytest.approx(9.12)


def test_iso_and_day_first_dates_give_the_same_day(tmp_path):
    df = analyse.load(export(tmp_path, "Date,Campaign,Impressions,Clicks,Cost\n2026-06-01,A,1,1,1\n01/06/2026,A,1,1,1\n"))
    assert df["date"].dt.strftime("%d %b").tolist() == ["01 Jun", "01 Jun"]


def test_a_missing_column_is_named_in_the_error(tmp_path):
    with pytest.raises(SystemExit, match="cost"):
        analyse.load(export(tmp_path, "Date,Campaign,Impressions,Clicks\n2026-05-20,A,1,1\n"))


def test_no_clicks_does_not_divide_by_zero(tmp_path):
    df = analyse.load(export(tmp_path, "Date,Campaign,Impressions,Clicks,Cost\n2026-05-20,A,0,0,0\n"))
    assert analyse.aggregate(df)["cpc"] == 0
