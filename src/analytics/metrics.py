"""Indicateurs financiers de MarketPulse (cahier des charges, section 5)."""

import pandas as pd

INDEX_TICKER = "^IXIC"


def _validate(prices: pd.DataFrame) -> None:
    if not isinstance(prices, pd.DataFrame):
        raise TypeError("prices doit être un DataFrame pandas.")
    if prices.empty:
        raise ValueError("Aucun prix à analyser.")
    if prices.isna().to_numpy().any():
        raise ValueError("Les prix contiennent des valeurs manquantes.")
    if (prices <= 0).to_numpy().any():
        raise ValueError("Les prix doivent être strictement positifs.")


def daily_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """r_t = P_t / P_(t-1) - 1. La première date (sans veille) est retirée."""
    _validate(prices)
    return prices.pct_change(fill_method=None).iloc[1:]


def cumulative_performance(prices: pd.DataFrame) -> pd.DataFrame:
    """R_t = P_t / P_0 - 1, en décimales."""
    _validate(prices)
    return prices / prices.iloc[0] - 1


def base_100(prices: pd.DataFrame) -> pd.DataFrame:
    """B_t = 100 * P_t / P_0. Repart de 100 au début de la période reçue."""
    _validate(prices)
    return prices / prices.iloc[0] * 100


def spread_vs_index(
    prices: pd.DataFrame, index_ticker: str = INDEX_TICKER
) -> pd.DataFrame:
    """Écart à l'indice en points de pourcentage : 100 * (R_action - R_indice)."""
    _validate(prices)
    if index_ticker not in prices.columns:
        raise KeyError(f"Colonne d'indice {index_ticker!r} introuvable.")
    perf = cumulative_performance(prices)
    return perf.drop(columns=index_ticker).sub(perf[index_ticker], axis=0) * 100
