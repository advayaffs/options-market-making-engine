import math

import pytest

from options_market_maker import LIMIT, Option, price_option, quote, simulate

CASES = [(95, 100.0, 0.1, 0.25), (100, 100.0, 0.04, 0.22), (105, 98.0, 0.5, 0.4)]


@pytest.mark.parametrize("strike,spot,years,vol", CASES)
def test_put_call_parity(strike, spot, years, vol):
    call = price_option(Option(strike, 30, "call"), spot, years, vol)
    put = price_option(Option(strike, 30, "put"), spot, years, vol)
    assert call.price - put.price == pytest.approx(spot - strike, abs=1e-9)   # zero rates
    assert call.delta - put.delta == pytest.approx(1, abs=1e-12)
    assert call.gamma == pytest.approx(put.gamma) and call.vega == pytest.approx(put.vega)


@pytest.mark.parametrize("kind", ["call", "put"])
@pytest.mark.parametrize("strike,spot,years,vol", CASES)
def test_greeks_match_finite_differences(kind, strike, spot, years, vol):
    option = Option(strike, 30, kind)
    m = price_option(option, spot, years, vol)
    p = lambda s=spot, t=years, v=vol: price_option(option, s, t, v).price
    h = 1e-3
    assert m.delta == pytest.approx((p(s=spot + h) - p(s=spot - h)) / (2 * h), rel=1e-5)
    assert m.gamma == pytest.approx((p(s=spot + h) - 2 * m.price + p(s=spot - h)) / h ** 2, rel=1e-3)
    assert m.vega == pytest.approx((p(v=vol + h) - p(v=vol - h)) / (2 * h), rel=1e-5)
    # Theta is the change per year as time passes, so remaining time falls.
    assert m.theta == pytest.approx(-(p(t=years + 1e-5) - p(t=years - 1e-5)) / 2e-5, rel=1e-4)


def test_expiry_value_is_intrinsic():
    assert price_option(Option(100, 1, "call"), 103, 0, 0.2).price == 3
    assert price_option(Option(100, 1, "put"), 103, 0, 0.2).price == 0


def test_quotes_respect_limits_and_lean_against_inventory():
    mark = price_option(Option(100, 30, "call"), 100, 0.1, 0.22)
    bid0, ask0 = quote(mark, 0)
    bid_long, ask_long = quote(mark, 4)
    assert bid0 < mark.price < ask0
    assert bid_long < bid0 and ask_long < ask0
    assert quote(mark, LIMIT)[0] is None and quote(mark, -LIMIT)[1] is None


@pytest.mark.parametrize("seed", range(5))
def test_attribution_reconciles_with_cash(seed):
    # simulate raises ArithmeticError if Greek attribution and marked cash differ.
    out = simulate(seed, 15, verbose=False)
    parts = sum(v for k, v in out.items() if k not in ("equity", "drawdown", "fills", "hedges"))
    assert parts == pytest.approx(out["equity"], abs=1e-6)


def test_hedging_reduces_risk():
    import statistics
    hedged = [simulate(s, 15, verbose=False)["equity"] for s in range(40)]
    naked = [simulate(s, math.inf, verbose=False)["equity"] for s in range(40)]
    assert statistics.stdev(hedged) < statistics.stdev(naked) / 2
