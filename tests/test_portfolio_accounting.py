"""Run: python test_portfolio_accounting.py (small, hand-calculated accounting cases)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # import p053 without installing
from p053.paths import DATA, AUTHOR, BASELINE, RESULTS
import numpy as np
import pandas as pd
from p053.portfolio_accounting import account_month, _validate_month, winsorized_zscore


def data(rows):
    d = pd.DataFrame(rows, columns=["date", "PERMNO", "ret", "delist", "tradable"])
    d["date"] = pd.to_datetime(d.date)
    d["active"] = ~d.delist
    d["eligible"] = ~d.delist
    d["return_flag"] = np.where(d.ret.isna(), "MISSING", "NA")
    return d


def main():
    cap = pd.Series({1: 50., 2: 50.})
    d = data([("2020-01-02", 1, np.nan, False, False), ("2020-01-02", 2, .1, False, True)])
    daily, sm, carry, ledger, _, _ = account_month(d, cap)
    assert np.isclose(daily.ret.iloc[0], .05)  # Missing half stays in the denominator.
    assert np.isclose(carry[1], .5/1.05)
    assert np.isclose(ledger.security_close.sum(), 1.05)

    d = data([("2020-01-02", 1, -.5, True, False), ("2020-01-02", 2, 0., False, True),
              ("2020-01-03", 2, .1, False, True)])
    daily, sm, carry, ledger, events, _ = account_month(d, cap)
    assert np.allclose(daily.ret, [-.25, .05/.75])
    assert np.isclose(sm["monthly_return"], -.2)
    assert np.isclose(daily.cash_value.iloc[-1], .25)  # Terminal cash earns zero; not reinvested.
    assert len(events) == 1 and events.fails_formation_type_filter.all()
    assert 1 not in carry
    assert abs(sm["reconciliation_error"]) < 1e-12

    d = data([("2020-01-02", 1, np.nan, True, False), ("2020-01-02", 2, 0., False, True)])
    base = account_month(d, cap, missing_terminal_return=0.)
    stress = account_month(d, cap, missing_terminal_return=-1.)
    assert np.isclose(base[1]["monthly_return"], 0.)
    assert np.isclose(stress[1]["monthly_return"], -.5)
    assert base[1]["missing_terminal_events"] == 1

    # Unknown mark at month-end carries into next month, even if absent from the new target.
    jan = data([("2020-01-31", 1, np.nan, False, False), ("2020-01-31", 2, 0., False, True)])
    held = account_month(jan, cap)[2]
    feb = data([("2020-02-03", 1, -.8, True, False), ("2020-02-03", 3, .1, False, True)])
    daily, sm, carry, ledger, events, _ = account_month(feb, pd.Series({3: 100.}), held)
    assert np.isclose(daily.ret.iloc[0], -.35)
    assert np.isclose(events.security_open.iloc[0], .5)
    assert np.isclose(ledger.loc[ledger.PERMNO.eq(3), "month_start_weight"].iloc[0], .5)
    assert not carry

    # A security with no row at all still has a value and is retained.
    absent = data([("2020-01-31", 2, .1, False, True)])
    daily, _, carry, ledger, _, _ = account_month(absent, cap)
    assert np.isclose(daily.ret.iloc[0], .05) and 1 in carry
    assert not ledger.loc[ledger.PERMNO.eq(1), "row_present"].iloc[0]

    # Total loss must not create new capital or NaN returns on subsequent dates.
    loss = data([("2020-01-02", 1, -1., True, False), ("2020-01-03", 2, .1, False, True)])
    result = account_month(loss, pd.Series({1: 1.}))
    assert np.allclose(result[0].ret, [-1., 0.]) and result[-1]
    future = account_month(absent, pd.Series({2: 1.}), exhausted=True)
    assert future[0].nav_close.iloc[-1] == 0

    # Prefix consistency: later observations cannot alter earlier holdings or returns.
    full = data([("2020-01-02", 1, .1, False, True), ("2020-01-02", 2, -.1, False, True),
                 ("2020-01-03", 1, -.2, True, False), ("2020-01-03", 2, .3, False, True)])
    first = account_month(full.iloc[:2], cap)[0]
    second = account_month(full, cap)[0]
    assert np.allclose(first.ret, second.ret.iloc[:1])
    try:
        _validate_month(pd.concat([full, full.iloc[:1]]))
        raise AssertionError("Duplicate source records were accepted")
    except ValueError:
        pass
    # Winsorize at the cross-sectional quantiles, then standardize with ddof=0 (hand-calculated).
    signal = pd.Series([-.5, 0., .1, .2, 3.], index=[1, 2, 3, 4, 5])
    winsor, z = winsorized_zscore(signal, (.25, .75))
    assert np.allclose(winsor, [0., 0., .1, .2, .2])          # 25%/75% quantiles are 0 and 0.2
    assert np.allclose(z, np.array([-1, -1, 0, 1, 1]) * .1 / np.sqrt(.008))
    assert np.isclose(z.mean(), 0) and np.isclose(z.std(ddof=0), 1)
    assert winsorized_zscore(pd.Series([.3, .3, .3]))[1].isna().all()   # no dispersion: no z-score
    print("PASS: missing marks, terminal cash, recovery sensitivity, cross-month carry, absent rows, total loss, prefix timing, duplicate rejection, winsorized z-score.")


if __name__ == "__main__":
    main()
