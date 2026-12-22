"""Test the Yahoo API."""

# pylint: disable=missing-docstring

import pandas as pd
import pytest
from tessa.price import yahoo


def test_rows_without_close_price_are_dropped(mocker):
    """Yahoo sometimes returns a row for the most recent day that has a volume but no
    prices.
    """
    ticker = mocker.patch("tessa.price.yahoo.yf.Ticker").return_value
    ticker.history.return_value = pd.DataFrame(
        {"Close": [1.0, 2.0, float("nan")], "Volume": [10, 20, 30]},
        index=pd.date_range("2026-12-17", periods=3, tz="Europe/Zurich"),
    )
    ticker._price_history._history_metadata = {"currency": "CHF"}
    df, crncy = yahoo.get_price_history("xx")
    assert df["close"].to_list() == [1.0, 2.0]
    assert crncy == "CHF"


@pytest.mark.parametrize(
    "query, expected_currency",
    [
        ("TSLA", "USD"),
        ("SPICHA.SW", "CHF"),
        ("ZAL.DE", "EUR"),
        ("ROG.SW", "CHF"),
    ],
)
@pytest.mark.net
def test_api_returns_reasonable_data(query: str, expected_currency: str):
    old_start_from = yahoo.START_FROM
    yahoo.START_FROM = "2022-01-01"
    df, crncy = yahoo.get_price_history(query)
    assert df.shape[0] > 0
    assert crncy == expected_currency
    yahoo.START_FROM = old_start_from


@pytest.mark.net
def test_non_existing_query_raises():
    with pytest.raises(Exception):
        yahoo.get_price_history("thisshouldntexistreally")
