import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from p053.alarm_books import monthly_positions
from p053.value_momentum import value_momentum_ledger


class ValueMomentumTest(unittest.TestCase):
    def setUp(self):
        self.dates = pd.to_datetime(["2020-01-30", "2020-01-31", "2020-02-03",
                                     "2020-02-28", "2020-03-02", "2020-03-03"])
        self.wml = pd.Series(.02, self.dates)
        self.value = pd.Series(-.04, self.dates)
        timed = pd.Series([.8, -.4, .9, .6, .9, .1], self.dates)
        alarm = pd.Series([0, 1, 0], pd.period_range("2020-01", periods=3, freq="M"))
        self.target, _ = monthly_positions(timed, alarm)
        self.resort = pd.Series([0., .3, 0., .4, 0., 0.], self.dates)

    def test_alarm_month_holds_formation_weight_and_reverses_both_legs(self):
        b = value_momentum_ledger(self.wml, self.value, self.target, self.resort)
        np.testing.assert_allclose(b.held_each.iloc[1:], [.5, -.2, -.2, .5, .5])
        np.testing.assert_allclose(b.gross.iloc[1:], [-.01, .004, .004, -.01, -.01])
        self.assertAlmostEqual(b.loc["2020-02-03", "wml_pnl"], -.004)
        self.assertAlmostEqual(b.loc["2020-02-03", "value_pnl"], .008)

    def test_close_rebalance_and_borrow_on_held_short(self):
        b = value_momentum_ledger(self.wml, self.value, self.target, self.resort)
        jan = b.loc["2020-01-31"]
        # Per leg: a +0.5 -> -0.2 reversal trades 1.4 in stocks.
        self.assertAlmostEqual(jan.wml_turnover, 1.4 + .06)
        self.assertAlmostEqual(jan.value_turnover, 1.4 + .088)
        self.assertAlmostEqual(jan.stock_cost, .99 * .001 * (2.8 + .06 + .088))
        self.assertAlmostEqual(jan.net, -.01 - jan.stock_cost - .015 / 252)
        self.assertAlmostEqual(jan.control_net, .01 - 1.01 * .001 * 1.46 - .5 * .015 / 252)
        feb = b.loc["2020-02-03"]
        self.assertAlmostEqual(feb.control_net, -.004 - .2 * .005 / 252)
        self.assertAlmostEqual(feb.net, .004 - .2 * (.015 + .005) / 252)
        self.assertEqual(b.value_turnover.iloc[-1], 0.)

    def test_missing_value_date_cannot_shorten_the_comparison(self):
        with self.assertRaises(ValueError):
            value_momentum_ledger(self.wml, self.value.iloc[1:], self.target, self.resort)


def check_reference_history():
    """Reconcile the optional local outputs against the v1129 reference sample."""
    from p053.paths import RESULTS

    flags = pd.read_csv(RESULTS / "H_m3_monthly_extended.csv", index_col="period")
    original = pd.read_csv(RESULTS / "H_crash_model_monthly.csv", index_col=0)
    historical = pd.period_range("1935-01", "2023-12", freq="M").astype(str)
    overlap = historical[historical >= "1950-01"]
    pd.testing.assert_index_equal(flags.loc[historical].index, historical, check_names=False)
    assert flags.loc["1935-01":"1949-12", "alarm"].sum() == 10
    np.testing.assert_array_equal(flags.loc[overlap, "alarm"], original.loc[overlap, "alarm M3: combined"])
    np.testing.assert_allclose(flags.loc[overlap, "prob"], original.loc[overlap, "prob M3: combined"],
                               atol=1e-12, rtol=0)
    net = pd.read_excel(RESULTS / "I_summary.xlsx", sheet_name="value_momentum_daily", index_col="date")
    original_net = pd.read_csv(RESULTS / "I_net_returns_daily.csv", index_col=0, parse_dates=True)
    reference = original_net.loc["1935":"2023", ["DM2016, monthly rebalancing", "skt: k+risk"]]
    pd.testing.assert_index_equal(net.index, reference.index, check_names=False)
    np.testing.assert_allclose(net[reference.columns], reference, atol=1e-12, rtol=0)
    assert net.shape == (23126, 5) and np.isfinite(net).all().all()
    expected = {
        "Dynamic half WML": (.881368215, 8.309700896, -25.146748711, 6),
        "Dynamic half WML + half HML Devil": (.983986853, 8.475902676, -23.741906742, 1),
        "M3 + FF3 monthly": (.930456910, 17.321633779, -45.098143730, 40),
    }
    for label, stats in expected.items():
        daily = net[label]
        monthly = (1 + daily).groupby(daily.index.to_period("M")).prod() - 1
        wealth = (1 + daily).cumprod()
        drawdown = (wealth / wealth.cummax().clip(lower=1) - 1).min()
        actual = (np.sqrt(252) * daily.mean() / daily.std(), 25200 * daily.mean(),
                  100 * drawdown, (monthly < -.10).sum())
        np.testing.assert_allclose(actual, stats, atol=1e-7, rtol=0, err_msg=label)
    print("Historical checks passed for 23,126 daily returns and 888 shared M3 forecasts.")


if __name__ == "__main__":
    history = "--history" in sys.argv
    if history:
        sys.argv.remove("--history")
    passed = unittest.main(exit=False).result.wasSuccessful()
    if not passed:
        sys.exit(1)
    if history:
        check_reference_history()
