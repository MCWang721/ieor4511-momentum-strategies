"""M3-sized raw WML and AQR HML Devil, with stock replication costs."""
import numpy as np
import pandas as pd

from . import strategy_core as sc


def load_value_returns(path):
    """USA is a daily decimal long-short return in the AQR workbook."""
    data = pd.read_excel(path, sheet_name="HML Devil", header=18, usecols=["DATE", "USA"])
    data = data.dropna(subset=["USA"])
    dates = pd.to_datetime(data["DATE"], format="%m/%d/%Y")
    returns = pd.Series(pd.to_numeric(data["USA"]).to_numpy(), index=dates, name="HML-d")
    if not returns.index.is_unique:
        raise ValueError("Duplicate HML Devil return date")
    return returns


def value_momentum_ledger(wml, value, target, resort, *, stock_bp=10., value_turnover=.44,
                          value_borrow=.015, loser_borrow=.015, winner_borrow=.005):
    """Use a seed day before evaluation and a session after the final formation close.

    All four Series use the same trading calendar. `target` is the total position
    decided at each close. `resort` is the WML two-leg re-sort per unit exposure.
    """
    dates = wml.index
    if not isinstance(dates, pd.DatetimeIndex) or not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError("Expected distinct trading dates in increasing order")
    for series in (wml, value, target, resort):
        if not series.index.equals(dates) or not np.isfinite(series).all():
            raise ValueError(f"Missing or misaligned ledger input: {series.name}")
    close = .5 * target
    held = close.shift(1)
    wml_pnl, value_pnl = held * wml, held * value
    gross = wml_pnl + value_pnl
    months = dates.to_period("M")
    formation = np.r_[months[:-1] != months[1:], False]
    resize = 2 * close.diff().abs()
    wml_traded = resize + close.abs() * resort
    value_traded = resize + close.abs() * value_turnover * formation
    stock_cost = (1 + gross) * (stock_bp / 1e4) * (wml_traded + value_traded)
    control_cost = (1 + wml_pnl) * (stock_bp / 1e4) * wml_traded
    wml_fee = sc.borrow_cost(close, loser_borrow, winner_borrow)
    value_fee = held.abs() * value_borrow / 252
    return pd.DataFrame({
        "close_each": close, "held_each": held, "wml_pnl": wml_pnl, "value_pnl": value_pnl,
        "gross": gross, "wml_turnover": wml_traded, "value_turnover": value_traded,
        "stock_cost": stock_cost, "wml_borrow": wml_fee, "value_borrow": value_fee,
        "net": gross - stock_cost - wml_fee - value_fee,
        "control_net": wml_pnl - control_cost - wml_fee,
    })
