"""Dashboard comparatif MarketPulse, lancé depuis la racine du dépôt."""

import logging
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

from src.analytics.metrics import base_100, cumulative_performance, spread_vs_index
from src.data.loader import END, START, TICKERS, DataUnavailableError, load_prices

logger = logging.getLogger(__name__)

PERIODS = {1: "1 mois", 3: "3 mois", 6: "6 mois", 12: "1 an"}
NAMES = {"NVDA": "NVIDIA", "MSFT": "Microsoft", "^IXIC": "NASDAQ Composite"}
COLORS = {"NVDA": "#087f5b", "MSFT": "#2563eb", "^IXIC": "#64748b"}


def select_period(prices: pd.DataFrame, months: int) -> pd.DataFrame:
    """Filtre les dates communes à partir de la dernière date disponible."""
    if months not in PERIODS:
        raise ValueError("Période non prise en charge.")
    if prices.empty:
        raise DataUnavailableError("Aucune date commune disponible.")
    if months == 12:
        # L'historique complet a déjà été borné par le chargeur.
        selected = prices
    else:
        cutoff = prices.index[-1] - pd.DateOffset(months=months)
        selected = prices.loc[prices.index >= cutoff]
    if len(selected) < 2:
        raise DataUnavailableError("Moins de deux dates communes sur la période.")
    return selected


def make_figure(normalized: pd.DataFrame) -> go.Figure:
    """Affiche les trois séries normalisées avec une légende et des unités."""
    fig = go.Figure()
    for ticker in TICKERS:
        fig.add_trace(
            go.Scatter(
                x=normalized.index,
                y=normalized[ticker],
                name=NAMES[ticker],
                mode="lines",
                line={
                    "color": COLORS[ticker],
                    "width": 2.5,
                    "dash": "dash" if ticker == "^IXIC" else "solid",
                },
                hovertemplate="%{y:.2f}<extra>%{fullData.name}</extra>",
            )
        )
    fig.add_hline(y=100, line_color="#cbd5e1", line_dash="dot")
    fig.update_layout(
        template="plotly_white",
        font={"family": "Arial, sans-serif", "color": "#334155", "size": 13},
        margin={"l": 55, "r": 20, "t": 55, "b": 55},
        height=420,
        xaxis_title="Date",
        yaxis_title="Base 100 (indice)",
        hovermode="x unified",
        hoverlabel={"bgcolor": "white"},
        legend={"orientation": "h", "y": 1.05, "yanchor": "bottom", "x": 0},
        xaxis={"showgrid": False, "hoverformat": "%d/%m/%Y"},
        yaxis={"gridcolor": "#e2e8f0"},
        paper_bgcolor="white",
        plot_bgcolor="white",
    )
    return fig


def metric_card(ticker: str, performance: float, spread: float | None) -> html.Div:
    """Une carte de performance, avec écart au benchmark en points de %."""
    tone = "positive" if performance > 0 else "negative" if performance < 0 else ""
    if spread is None:
        detail = "Indice de référence"
        spread_tone = ""
    else:
        detail = f"{spread:+.2f} pts de % vs NASDAQ"
        spread_tone = "positive" if spread > 0 else "negative" if spread < 0 else ""
    return html.Div(
        [
            html.Div(
                [
                    html.Span(
                        className="series-dot", style={"background": COLORS[ticker]}
                    ),
                    html.Span(NAMES[ticker], className="kpi-name"),
                    html.Span(ticker, className="ticker"),
                ],
                className="kpi-heading",
            ),
            html.Div(f"{performance:+.2%}", className=f"kpi-value {tone}"),
            html.Div(detail, className=f"kpi-detail {spread_tone}"),
        ],
        className="kpi-card",
    )


def empty_figure() -> go.Figure:
    """Retourne un graphique sans données, pour ne jamais afficher de faux prix."""
    fig = go.Figure()
    fig.update_layout(
        template="plotly_white",
        height=420,
        xaxis={"visible": False},
        yaxis={"visible": False},
        annotations=[
            {
                "text": "Aucune donnée à afficher",
                "showarrow": False,
                "font": {"size": 16},
            }
        ],
    )
    return fig


def dashboard_content(prices: pd.DataFrame, months: int):
    """Calcule le contenu de la vue pour un filtre, sans appel à Yahoo Finance."""
    selected = select_period(prices, months)
    normalized = base_100(selected)
    performances = cumulative_performance(selected).iloc[-1]
    spreads = spread_vs_index(selected).iloc[-1]
    cards = [
        metric_card(ticker, performances[ticker], spreads.get(ticker))
        for ticker in TICKERS
    ]
    period_label = (
        f"{selected.index[0]:%d/%m/%Y} – {selected.index[-1]:%d/%m/%Y}"
        f" · {len(selected)} jours de cotation communs"
    )
    dropped = prices.attrs.get("dropped_dates", 0)
    warning = (
        f"Historique incomplet : {dropped} date(s) écartée(s) faute de prix communs "
        "sur l'historique annuel."
        if dropped
        else ""
    )
    return make_figure(normalized), cards, period_label, warning


def create_app(price_loader=load_prices) -> Dash:
    """Construit l'application ; un chargeur injectable permet des tests hors ligne."""
    app = Dash(
        __name__,
        title="MarketPulse | Pro Trader",
        assets_folder=str(Path(__file__).with_name("assets")),
    )

    # Charger une seule fois : le filtre ne déclenche aucun téléchargement.
    prices = None
    load_error = ""
    try:
        prices = price_loader()
    except DataUnavailableError as exc:
        load_error = f"Données indisponibles : {exc}"
    except Exception:
        logger.exception("Échec de la récupération des prix.")
        load_error = (
            "Impossible de récupérer les prix. Vérifiez la connexion à Yahoo Finance."
        )

    app.layout = html.Main(
        [
            html.Header(
                [
                    html.Div(
                        [
                            html.Div("PRO TRADER · ESILV IF1", className="eyebrow"),
                            html.H1("MarketPulse"),
                            html.P("NVIDIA et Microsoft face au NASDAQ Composite"),
                        ]
                    ),
                    html.Div(
                        [
                            html.Span("SOURCE", className="eyebrow"),
                            html.Strong("Yahoo Finance"),
                            html.Span(f"{START} → {END} · Quotidien"),
                        ],
                        className="source",
                    ),
                ],
                className="header",
            ),
            html.Section(
                [
                    html.Div(
                        [
                            html.H2("Performance comparée"),
                            html.P(id="period-info", className="muted"),
                        ]
                    ),
                    html.Fieldset(
                        [
                            html.Legend("Période"),
                            dcc.RadioItems(
                                options=[
                                    {"label": label, "value": months}
                                    for months, label in PERIODS.items()
                                ],
                                value=12,
                                id="period",
                                className="period-options",
                            ),
                        ],
                        className="period-control",
                    ),
                ],
                className="toolbar",
            ),
            html.Div(id="data-message", className="data-message", role="status"),
            html.Section(
                id="kpis", className="kpi-grid", **{"aria-label": "Performances"}
            ),
            html.Section(
                [
                    html.H2("Évolution en base 100"),
                    html.P(
                        "Chaque série repart de 100 à la première date de la période.",
                        className="muted",
                    ),
                    dcc.Graph(
                        id="performance-chart",
                        figure=empty_figure(),
                        config={"displayModeBar": False, "responsive": True},
                    ),
                ],
                className="chart-panel",
            ),
            html.Footer(
                [
                    html.Strong("Méthodologie"),
                    html.P(
                        "Clôtures ajustées pour les actions (dividendes inclus), "
                        "indice de prix pour le NASDAQ Composite. "
                        "Seules les dates communes sont conservées ; "
                        "les écarts sont exprimés en points de pourcentage."
                    ),
                ],
                className="methodology",
            ),
        ],
        className="dashboard",
    )

    @app.callback(
        Output("performance-chart", "figure"),
        Output("kpis", "children"),
        Output("period-info", "children"),
        Output("data-message", "children"),
        Input("period", "value"),
    )
    def update_dashboard(months):
        if prices is None:
            return empty_figure(), [], "", load_error
        try:
            return dashboard_content(prices, months)
        except (DataUnavailableError, ValueError, KeyError) as exc:
            return empty_figure(), [], "", f"Données inexploitables : {exc}"

    return app


if __name__ == "__main__":
    create_app().run(debug=False)
