"""Tests des indicateurs financiers, sur des données fictives."""

from pathlib import Path

import pandas as pd
import pytest

from src.analytics.metrics import (
    base_100,
    cumulative_performance,
    daily_returns,
    spread_vs_index,
)

FIXTURE = Path(__file__).parent / "fixtures" / "prices_sample.csv"


@pytest.fixture
def prices():
    """Trois jours de prix choisis pour des résultats calculables à la main."""
    index = pd.to_datetime(["2026-01-02", "2026-01-05", "2026-01-06"])
    index.name = "date"
    return pd.DataFrame(
        {
            "NVDA": [100.0, 110.0, 121.0],
            "MSFT": [200.0, 190.0, 209.0],
            "^IXIC": [1000.0, 1010.0, 1030.2],
        },
        index=index,
    )


def test_daily_returns_known_values(prices):
    result = daily_returns(prices)
    assert len(result) == 2
    assert result["NVDA"].tolist() == pytest.approx([0.10, 0.10])
    assert result["MSFT"].tolist() == pytest.approx([-0.05, 0.10])
    assert result["^IXIC"].tolist() == pytest.approx([0.01, 0.02])


def test_cumulative_performance_known_values(prices):
    result = cumulative_performance(prices)
    assert result.iloc[0].tolist() == pytest.approx([0.0, 0.0, 0.0])
    assert result.iloc[-1].tolist() == pytest.approx([0.21, 0.045, 0.0302])


def test_cumulative_matches_compounded_daily_returns(prices):
    compounded = (1 + daily_returns(prices)).prod() - 1
    last = cumulative_performance(prices).iloc[-1]
    assert compounded.tolist() == pytest.approx(last.tolist())


def test_base_100_starts_at_100(prices):
    result = base_100(prices)
    assert result.iloc[0].tolist() == pytest.approx([100.0, 100.0, 100.0])
    assert result.iloc[-1].tolist() == pytest.approx([121.0, 104.5, 103.02])


def test_base_100_recomputed_on_a_sub_period(prices):
    result = base_100(prices.iloc[1:])
    assert result.iloc[0].tolist() == pytest.approx([100.0, 100.0, 100.0])
    assert result["NVDA"].iloc[-1] == pytest.approx(110.0)


def test_spread_vs_index_in_percentage_points(prices):
    result = spread_vs_index(prices)
    assert list(result.columns) == ["NVDA", "MSFT"]
    assert result["NVDA"].iloc[-1] == pytest.approx(17.98)
    assert result["MSFT"].iloc[-1] == pytest.approx(1.48)


def test_spread_vs_index_missing_index_raises(prices):
    with pytest.raises(KeyError):
        spread_vs_index(prices.drop(columns="^IXIC"))


def test_metrics_on_shared_fixture():
    prices = pd.read_csv(FIXTURE, index_col="date", parse_dates=True)
    assert base_100(prices).iloc[0].tolist() == pytest.approx([100.0] * 3)
    assert len(daily_returns(prices)) == len(prices) - 1
    assert list(spread_vs_index(prices).columns) == ["NVDA", "MSFT"]


@pytest.mark.parametrize(
    "func", [daily_returns, cumulative_performance, base_100, spread_vs_index]
)
def test_empty_prices_raise(func):
    with pytest.raises(ValueError):
        func(pd.DataFrame())


def test_missing_value_raises(prices):
    prices.iloc[1, 0] = float("nan")
    with pytest.raises(ValueError):
        base_100(prices)


def test_non_positive_price_raises(prices):
    prices.iloc[0, 1] = 0.0
    with pytest.raises(ValueError):
        cumulative_performance(prices)
