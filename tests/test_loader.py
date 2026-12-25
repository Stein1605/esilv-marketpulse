"""Tests de la couche de données, sans accès réseau."""

from pathlib import Path

import pandas as pd
import pytest

from src.data.loader import TICKERS, DataUnavailableError, align_prices, load_prices

FIXTURE = Path(__file__).parent / "fixtures" / "prices_sample.csv"


def fake_downloader(ticker, start, end):
    """Remplace Yahoo Finance par les données fictives."""
    data = pd.read_csv(FIXTURE, index_col="date", parse_dates=True)
    return data[ticker]


def make_series(values, dates):
    return pd.Series(values, index=pd.to_datetime(dates))


def test_load_prices_returns_expected_format():
    prices = load_prices(downloader=fake_downloader)

    assert list(prices.columns) == list(TICKERS)
    assert prices.index.name == "date"
    assert prices.index.is_monotonic_increasing
    assert len(prices) == 4
    assert prices.attrs["dropped_dates"] == 0


def test_only_common_dates_are_kept():
    prices = align_prices(
        {
            "NVDA": make_series([1.0, 2.0], ["2026-01-05", "2026-01-06"]),
            "MSFT": make_series([3.0, 4.0], ["2026-01-06", "2026-01-07"]),
        }
    )

    assert list(prices.index) == [pd.Timestamp("2026-01-06")]
    assert prices.attrs["dropped_dates"] == 2


def test_missing_and_negative_prices_are_removed():
    dates = ["2026-01-05", "2026-01-06", "2026-01-07"]
    prices = align_prices(
        {
            "NVDA": make_series([1.0, None, 3.0], dates),
            "MSFT": make_series([4.0, 5.0, -1.0], dates),
        }
    )

    assert list(prices.index) == [pd.Timestamp("2026-01-05")]


def test_empty_series_raises_an_explicit_error():
    with pytest.raises(DataUnavailableError, match="NVDA"):
        align_prices({"NVDA": pd.Series(dtype=float)})
