"""Acquisition et préparation des prix de NVDA, MSFT et du NASDAQ Composite."""

import logging

import pandas as pd
import yfinance as yf

TICKERS = ("NVDA", "MSFT", "^IXIC")
START = "2025-12-24"
END = "2026-12-23"

logger = logging.getLogger(__name__)


class DataUnavailableError(Exception):
    """Les données demandées sont vides ou inexploitables."""


def download_close(ticker: str, start: str, end: str) -> pd.Series:
    """Télécharge la clôture ajustée d'un symbole, date de fin incluse."""
    # Yahoo exclut la date de fin : on ajoute un jour.
    end_excluded = pd.Timestamp(end) + pd.Timedelta(days=1)
    data = yf.download(
        ticker,
        start=start,
        end=end_excluded.strftime("%Y-%m-%d"),
        auto_adjust=True,
        progress=False,
    )
    if data is None or data.empty:
        raise DataUnavailableError(f"Aucune donnée reçue pour {ticker}.")
    close = data["Close"]
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]
    return close


def clean_series(series: pd.Series, ticker: str) -> pd.Series:
    """Trie les dates, retire les doublons et les prix non valides."""
    cleaned = pd.to_numeric(series, errors="coerce")
    index = pd.DatetimeIndex(cleaned.index)
    if index.tz is not None:
        index = index.tz_localize(None)
    cleaned.index = index.normalize()
    cleaned = cleaned[~cleaned.index.duplicated(keep="last")].sort_index()
    cleaned = cleaned[cleaned > 0]
    if cleaned.empty:
        raise DataUnavailableError(f"Aucun prix valide pour {ticker}.")
    return cleaned.rename(ticker)


def align_prices(series_by_ticker: dict[str, pd.Series]) -> pd.DataFrame:
    """Garde uniquement les dates communes à toutes les séries.

    Le nombre de dates écartées est disponible dans `attrs["dropped_dates"]`.
    """
    cleaned = [clean_series(s, t) for t, s in series_by_ticker.items()]
    all_dates = pd.concat(cleaned, axis=1, join="outer", sort=True)
    prices = all_dates.dropna().sort_index()
    if prices.empty:
        raise DataUnavailableError("Aucune date commune entre les séries.")
    dropped = len(all_dates) - len(prices)
    if dropped:
        logger.warning("%d date(s) écartée(s) faute de données communes.", dropped)
    prices.index.name = "date"
    prices.attrs["dropped_dates"] = dropped
    return prices


def load_prices(start: str = START, end: str = END, downloader=download_close):
    """Renvoie les prix alignés : index `date`, une colonne par symbole."""
    return align_prices({t: downloader(t, start, end) for t in TICKERS})
