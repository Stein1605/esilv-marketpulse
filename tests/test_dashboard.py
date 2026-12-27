"""Tests du filtre et de la restitution Dash, sans réseau."""

import pandas as pd
import pytest

from src.app.main import create_app, dashboard_content, select_period
from src.data.loader import DataUnavailableError


@pytest.fixture
def prices():
    dates = pd.to_datetime(
        ["2025-12-24", "2026-06-23", "2026-09-23", "2026-11-23", "2026-12-23"]
    )
    return pd.DataFrame(
        {
            "NVDA": [50, 80, 90, 100, 120],
            "MSFT": [100, 150, 180, 200, 210],
            "^IXIC": [500, 700, 800, 1000, 1100],
        },
        index=dates,
    )


@pytest.mark.parametrize(
    ("months", "first_date", "count"),
    [
        (1, "2026-11-23", 2),
        (3, "2026-09-23", 3),
        (6, "2026-06-23", 4),
        (12, "2025-12-24", 5),
    ],
)
def test_select_period(prices, months, first_date, count):
    result = select_period(prices, months)
    assert result.index[0] == pd.Timestamp(first_date)
    assert result.index[-1] == prices.index[-1]
    assert len(result) == count


def test_dashboard_rebases_and_updates_kpis(prices):
    figure, cards, period, warning = dashboard_content(prices, 1)

    assert len(figure.data) == 3
    assert [trace.y[0] for trace in figure.data] == pytest.approx([100] * 3)
    assert [trace.y[-1] for trace in figure.data] == pytest.approx([120, 105, 110])
    assert cards[0].children[1].children == "+20.00%"
    assert cards[0].children[2].children == "+10.00 pts de % vs NASDAQ"
    assert cards[1].children[2].children == "-5.00 pts de % vs NASDAQ"
    assert cards[2].children[1].children == "+10.00%"
    assert "23/11/2026" in period
    assert warning == ""


def test_missing_dates_are_reported(prices):
    prices.attrs["dropped_dates"] = 3
    _, _, _, warning = dashboard_content(prices, 12)
    assert "3 date(s) écartée(s)" in warning


def test_too_few_dates_raises_explicit_error(prices):
    with pytest.raises(DataUnavailableError, match="Moins de deux dates"):
        select_period(prices.iloc[-1:], 1)


def test_invalid_period_raises(prices):
    with pytest.raises(ValueError, match="Période"):
        select_period(prices, 2)


def call_dashboard(app, months):
    """Appelle le vrai callback Dash via son endpoint, sans navigateur."""
    client = app.server.test_client()
    callback_id = next(iter(app.callback_map))
    response = client.post(
        "/_dash-update-component",
        json={
            "output": callback_id,
            "outputs": [
                {"id": "performance-chart", "property": "figure"},
                {"id": "kpis", "property": "children"},
                {"id": "period-info", "property": "children"},
                {"id": "data-message", "property": "children"},
            ],
            "inputs": [{"id": "period", "property": "value", "value": months}],
            "state": [],
            "changedPropIds": ["period.value"],
        },
    )
    assert response.status_code == 200
    return response.get_json()["response"]


def test_dash_callback_loads_only_once(prices):
    calls = []

    def loader():
        calls.append(True)
        return prices

    app = create_app(price_loader=loader)
    assert app.server.test_client().get("/").status_code == 200
    first = call_dashboard(app, 1)
    second = call_dashboard(app, 6)
    assert len(calls) == 1
    assert "23/11/2026" in first["period-info"]["children"]
    assert "23/06/2026" in second["period-info"]["children"]
    assert len(second["performance-chart"]["figure"]["data"]) == 3


def test_dashboard_unavailable_data_displays_error():
    def unavailable():
        raise DataUnavailableError("Aucune donnée reçue.")

    result = call_dashboard(create_app(price_loader=unavailable), 12)
    assert "Données indisponibles" in result["data-message"]["children"]
    assert result["kpis"]["children"] == []
    assert result["performance-chart"]["figure"]["data"] == []
