"""Unit tests for arbedge-mcp fee math, v2 client, and MCP tool wrappers."""

from __future__ import annotations

import asyncio
import json
from typing import Any

import pytest
from arbedge_mcp import compute_cross_venue_arb, kalshi_fee, polymarket_us_fee
from arbedge_mcp import server as mcp_server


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


def test_scan_us_4venue_spreads_mcp_tool(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_v2_spreads(**kwargs: Any) -> dict[str, Any]:
        assert kwargs["venue"] == "novig"
        return {
            "summary": {
                "total_markets": 921,
                "multi_venue_3plus_count": 217,
            },
            "items": [
                {
                    "event_title": "PHI 76ers vs. LA Clippers - O/U 227.5",
                    "category": "nba",
                    "venues_quoted": ["kalshi", "polymarket_us", "novig"],
                    "best_yes_venue": "polymarket_us",
                    "best_yes_ask": 0.47,
                    "best_no_venue": "novig",
                    "best_no_ask": 0.49,
                    "best_exec_cheaper_venue": "novig",
                    "best_exec_savings_cents": 2.5,
                    "days_to_settle": 1.2,
                    "best_arb": {
                        "legs": [
                            {"venue": "polymarket_us"},
                            {"venue": "novig"},
                        ],
                        "combined_ask": 0.96,
                        "net_edge_cents": 2.3,
                        "net_roi_pct": 2.35,
                        "rule_status": "verified",
                        "executable": True,
                    },
                }
            ],
        }

    async def fake_v2_status() -> dict[str, Any]:
        return {
            "cdna_enabled": True,
            "cdna_eligible_instruments": 6403,
            "novig_enabled": True,
            "novig_game_markets_cached": 1176,
        }

    monkeypatch.setattr(mcp_server._client, "aget_us_v2_spreads", fake_v2_spreads)
    monkeypatch.setattr(mcp_server._client, "aget_us_v2_status", fake_v2_status)

    raw = asyncio.run(mcp_server.scan_us_4venue_spreads(venue="novig", limit=5))
    parsed = json.loads(raw)
    assert parsed["returned"] == 1
    assert parsed["items"][0]["best_arb_venues"] == ["polymarket_us", "novig"]
    assert parsed["items"][0]["best_arb_net_edge_cents"] == 2.3

    raw_status = asyncio.run(mcp_server.get_us_4venue_status())
    status = json.loads(raw_status)
    assert status["cdna_eligible_instruments"] == 6403
    assert status["novig_game_markets_cached"] == 1176
