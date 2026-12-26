"""Unit tests for arbedge-mcp fee math and SDK client."""

from __future__ import annotations

import pytest
from arbedge_mcp import compute_cross_venue_arb, kalshi_fee, polymarket_us_fee


def test_kalshi_and_polymarket_us_parabolic_fees() -> None:
    # 100ct @ 0.50: 0.07 * 100 * 0.25 = $1.75
    assert kalshi_fee(100, 0.50, role="taker") == pytest.approx(1.75)
    # Maker 100ct @ 0.50: 0.0175 * 100 * 0.25 = $0.4375 -> $0.44 rounded up
    assert kalshi_fee(100, 0.50, role="maker") == pytest.approx(0.44)
    # Poly US API std: 0.0695 * 100 * 0.25 = $1.7375 -> $1.74 rounded up
    assert polymarket_us_fee(100, 0.50, tier="api_std") == pytest.approx(1.74)
    # Poly US API promo (70% rebate): 1.7375 * 0.30 = $0.52125 -> $0.53
    assert polymarket_us_fee(100, 0.50, tier="api_promo") == pytest.approx(0.53)
    # Poly US Retail Tier 1 (0.11): 0.11 * 100 * 0.25 = $2.75
    assert polymarket_us_fee(100, 0.50, tier="retail") == pytest.approx(2.75)


def test_cross_venue_arb_calculation() -> None:
    calc = compute_cross_venue_arb(
        kalshi_ask=0.45,
        poly_ask=0.48,
        contracts=100,
        poly_venue="polymarket_us",
        poly_tier="api_std",
    )
    assert calc.combined_ask == pytest.approx(0.93)
    assert calc.gross_edge_cents == pytest.approx(7.0)
    assert calc.kalshi_fee_usd == pytest.approx(1.74)
    assert calc.poly_fee_usd == pytest.approx(1.74)
    assert calc.net_profit_usd == pytest.approx(3.52)
    assert calc.is_profitable is True

    # Global Polymarket CLOB has 0% taker fee
    calc_global = compute_cross_venue_arb(
        kalshi_ask=0.45,
        poly_ask=0.48,
        contracts=100,
        poly_venue="polymarket",
    )
    assert calc_global.poly_fee_usd == 0.0
    assert calc_global.net_profit_usd == pytest.approx(5.26)
