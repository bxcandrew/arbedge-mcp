"""Exact Kalshi & Polymarket US parabolic fee math and cross-venue arb calculator."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Literal

PolyVenue = Literal["polymarket_us", "polymarket"]
PolyUsFeeTier = Literal["api_std", "api_promo", "retail"]

KALSHI_TAKER_RATE = 0.07
KALSHI_MAKER_RATE = 0.0175
POLY_US_RATES: dict[PolyUsFeeTier, tuple[float, float]] = {
    "api_std": (0.0695, 0.0),
    "api_promo": (0.0695, 0.70),
    "retail": (0.11, 0.0),
}


def _round_up_cent(usd: float) -> float:
    return math.ceil(max(0.0, usd) * 100.0 - 1e-12) / 100.0


def kalshi_fee(
    contracts: int,
    price: float,
    *,
    role: Literal["taker", "maker"] = "taker",
    round_up_cent: bool = True,
) -> float:
    """Compute Kalshi parabolic fee in USD: ``rate * contracts * p * (1 - p)``."""
    if contracts <= 0 or price <= 0.0 or price >= 1.0:
        return 0.0
    rate = KALSHI_TAKER_RATE if role == "taker" else KALSHI_MAKER_RATE
    raw = rate * contracts * price * (1.0 - price)
    return _round_up_cent(raw) if round_up_cent else round(raw, 6)


def polymarket_us_fee(
    contracts: int,
    price: float,
    *,
    tier: PolyUsFeeTier = "api_std",
    round_up_cent: bool = True,
) -> float:
    """Compute Polymarket US (CFTC DCM) parabolic taker fee in USD."""
    if contracts <= 0 or price <= 0.0 or price >= 1.0:
        return 0.0
    rate, rebate_pct = POLY_US_RATES[tier]
    raw = rate * contracts * price * (1.0 - price) * (1.0 - rebate_pct)
    return _round_up_cent(raw) if round_up_cent else round(raw, 6)


@dataclass(frozen=True, slots=True)
class ArbCalculation:
    """Fee-adjusted two-leg prediction-market arbitrage breakdown."""

    contracts: int
    kalshi_ask: float
    poly_ask: float
    poly_venue: PolyVenue
    poly_tier: PolyUsFeeTier
    combined_ask: float
    gross_edge_cents: float
    kalshi_fee_usd: float
    poly_fee_usd: float
    total_cost_usd: float
    net_profit_usd: float
    net_edge_cents: float
    net_roi_pct: float
    is_profitable: bool

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def compute_cross_venue_arb(
    *,
    kalshi_ask: float,
    poly_ask: float,
    contracts: int = 100,
    poly_venue: PolyVenue = "polymarket_us",
    poly_tier: PolyUsFeeTier = "api_std",
    kalshi_role: Literal["taker", "maker"] = "taker",
) -> ArbCalculation:
    """Compute exact fee-adjusted net profit and ROI for a complementary cross-venue pair."""
    if contracts <= 0:
        raise ValueError("contracts must be positive")
    if not (0.0 < kalshi_ask < 1.0) or not (0.0 < poly_ask < 1.0):
        raise ValueError("prices must be strictly between 0 and 1")

    combined = round(kalshi_ask + poly_ask, 4)
    gross_edge_cents = round((1.0 - combined) * 100.0, 2)
    k_fee = kalshi_fee(contracts, kalshi_ask, role=kalshi_role, round_up_cent=True)
    p_fee = (
        polymarket_us_fee(contracts, poly_ask, tier=poly_tier, round_up_cent=True)
        if poly_venue == "polymarket_us"
        else 0.0
    )
    total_cost = round(contracts * combined + k_fee + p_fee, 4)
    net_profit = round(contracts * 1.0 - total_cost, 4)
    net_edge_cents = round((net_profit / contracts) * 100.0, 2)
    net_roi_pct = round((net_profit / total_cost) * 100.0, 2) if total_cost > 0 else 0.0
    return ArbCalculation(
        contracts=contracts,
        kalshi_ask=kalshi_ask,
        poly_ask=poly_ask,
        poly_venue=poly_venue,
        poly_tier=poly_tier,
        combined_ask=combined,
        gross_edge_cents=gross_edge_cents,
        kalshi_fee_usd=k_fee,
        poly_fee_usd=p_fee,
        total_cost_usd=total_cost,
        net_profit_usd=net_profit,
        net_edge_cents=net_edge_cents,
        net_roi_pct=net_roi_pct,
        is_profitable=net_profit > 0.0,
    )
