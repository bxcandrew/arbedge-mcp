"""Model Context Protocol (MCP) server for ArbEdge prediction-market intelligence."""

from __future__ import annotations

import json
from typing import Literal

try:
    from mcp.server.mcpserver import MCPServer as _MCPServer
except ImportError:  # pragma: no cover - mcp 1.x compatibility
    from mcp.server.fastmcp import FastMCP as _MCPServer  # type: ignore[assignment]

from arbedge_mcp.client import SIGNUP_URL, ArbEdgeClient
from arbedge_mcp.fees import PolyUsFeeTier, PolyVenue, compute_cross_venue_arb

mcp = _MCPServer("arbedge")
_client = ArbEdgeClient()


def _attach_access_note(payload: dict[str, object]) -> str:
    if not _client.api_key:
        payload["access_note"] = (
            f"Running in public preview mode. Create a free account at {SIGNUP_URL} "
            "and set ARBEDGE_API_KEY to unlock 250-2,500 live pairs, CSV exports, and SSE."
        )
    return json.dumps(payload, indent=2)


@mcp.tool()
async def scan_us_regulated_spreads(
    category: str | None = None,
    fee_tier: PolyUsFeeTier = "api_std",
    only_positive: bool = False,
    limit: int = 20,
) -> str:
    """Scan live CFTC-regulated Kalshi <-> Polymarket US spreads and Best-Execution savings.

    Args:
        category: Optional category filter (e.g. 'nfl', 'nba', 'nhl', 'cfb', 'epl', 'weather').
        fee_tier: Polymarket US fee schedule: 'api_std' (0.0695), 'api_promo' (70% rebate),
            or 'retail' (0.11).
        only_positive: If True, return only fee-positive arbitrage pairs.
        limit: Number of pairs to return (up to 25 unauthenticated, 250-2500 with API key).
    """
    data = await _client.aget_us_spreads(
        category=category,
        fee_tier=fee_tier,
        only_positive=only_positive,
        limit=max(1, min(limit, 500)),
    )
    items = [
        {
            "event_title": it.get("event_title"),
            "category": it.get("category"),
            "rule_status": it.get("rule_status"),
            "kalshi_ticker": it.get("kalshi_ticker"),
            "poly_us_slug": it.get("poly_us_slug"),
            "kalshi_ask": it.get("best_arb_kalshi_ask"),
            "poly_us_ask": it.get("best_arb_poly_ask"),
            "gross_edge_cents": it.get("gross_edge_cents"),
            "net_edge_std_cents": it.get("net_edge_std_cents"),
            "net_edge_promo_cents": it.get("net_edge_promo_cents"),
            "best_exec_cheaper_venue": it.get("best_exec_cheaper_venue"),
            "best_exec_savings_cents": it.get("best_exec_savings_cents"),
            "days_to_settle": it.get("days_to_settle"),
        }
        for it in (data.get("items") or [])
    ]
    return _attach_access_note(
        {
            "summary": data.get("summary"),
            "returned": len(items),
            "items": items,
        }
    )


@mcp.tool()
async def scan_us_4venue_spreads(
    category: str | None = None,
    venue: Literal["kalshi", "polymarket_us", "novig", "cdna"] | None = None,
    fee_tier: PolyUsFeeTier = "api_std",
    only_positive: bool = False,
    limit: int = 20,
) -> str:
    """Scan live 4-venue CFTC US spreads across Kalshi, Polymarket US, Novig, and Crypto.com CDNA.

    Args:
        category: Optional category filter (e.g. 'nfl', 'nba', 'nhl', 'cfb', 'cbb', 'epl', 'weather').
        venue: Optional venue filter ('kalshi', 'polymarket_us', 'novig', or 'cdna').
        fee_tier: Polymarket US fee schedule: 'api_std' (0.0695), 'api_promo' (70% rebate),
            or 'retail' (0.11).
        only_positive: If True, return only fee-positive arbitrage markets.
        limit: Number of canonical markets to return (up to 25 unauthenticated, 500 with API key).
    """
    data = await _client.aget_us_v2_spreads(
        category=category,
        venue=venue,
        fee_tier=fee_tier,
        only_positive=only_positive,
        limit=max(1, min(limit, 500)),
    )
    items = []
    for it in data.get("items") or []:
        best_arb = it.get("best_arb") or {}
        legs = best_arb.get("legs") or []
        items.append(
            {
                "event_title": it.get("event_title"),
                "category": it.get("category"),
                "venues_quoted": it.get("venues_quoted") or [],
                "best_yes_venue": it.get("best_yes_venue"),
                "best_yes_ask": it.get("best_yes_ask"),
                "best_no_venue": it.get("best_no_venue"),
                "best_no_ask": it.get("best_no_ask"),
                "best_exec_cheaper_venue": it.get("best_exec_cheaper_venue"),
                "best_exec_savings_cents": it.get("best_exec_savings_cents"),
                "best_arb_venues": [leg.get("venue") for leg in legs if isinstance(leg, dict)],
                "best_arb_combined_ask": best_arb.get("combined_ask"),
                "best_arb_net_edge_cents": best_arb.get("net_edge_cents"),
                "best_arb_net_roi_pct": best_arb.get("net_roi_pct"),
                "rule_status": best_arb.get("rule_status"),
                "executable": best_arb.get("executable"),
                "days_to_settle": it.get("days_to_settle"),
            }
        )
    return _attach_access_note(
        {
            "summary": data.get("summary"),
            "returned": len(items),
            "items": items,
        }
    )


@mcp.tool()
async def get_us_4venue_status() -> str:
    """Check live feed health and market counts for Kalshi, Polymarket US, Novig, and Crypto.com CDNA."""
    data = await _client.aget_us_v2_status()
    return json.dumps(data, indent=2)


@mcp.tool()
async def scan_global_spreads(
    sport: str | None = None,
    limit: int = 10,
) -> str:
    """Scan live Kalshi <-> Global Polymarket.com spreads and Best-Execution line shopping.

    Args:
        sport: Optional category/sport filter (e.g. 'NBA', 'NFL', 'EPL', 'NHL', 'Politics').
        limit: Number of spreads to return (top 5 unauthenticated, up to 500 with API key).
    """
    data = await _client.aget_global_spreads(sport=sport, limit=max(1, min(limit, 200)))
    return _attach_access_note(
        {
            "total": data.get("total"),
            "returned": len(data.get("items") or []),
            "items": data.get("items") or [],
        }
    )


@mcp.tool()
def calculate_arb_fees(
    kalshi_ask: float,
    poly_ask: float,
    contracts: int = 100,
    poly_venue: PolyVenue = "polymarket_us",
    poly_tier: PolyUsFeeTier = "api_std",
    kalshi_role: Literal["taker", "maker"] = "taker",
) -> str:
    """Calculate exact Kalshi + Polymarket US/Global fees, net edge, and net ROI offline.

    Args:
        kalshi_ask: Kalshi leg ask price between 0.01 and 0.99 (e.g. 0.45).
        poly_ask: Complementary Polymarket leg ask price between 0.01 and 0.99 (e.g. 0.47).
        contracts: Number of contract pairs (default 100).
        poly_venue: 'polymarket_us' (CFTC parabolic fee) or 'polymarket' (Global CLOB 0% fee).
        poly_tier: 'api_std' (0.0695), 'api_promo' (70% rebate), or 'retail' (0.11).
        kalshi_role: 'taker' (0.07) or 'maker' (0.0175).
    """
    calc = compute_cross_venue_arb(
        kalshi_ask=kalshi_ask,
        poly_ask=poly_ask,
        contracts=contracts,
        poly_venue=poly_venue,
        poly_tier=poly_tier,
        kalshi_role=kalshi_role,
    )
    return json.dumps(calc.to_dict(), indent=2)


@mcp.tool()
async def get_live_opportunities(
    sport: str | None = None,
    status: Literal["all", "open", "closed"] = "all",
    limit: int = 15,
) -> str:
    """Fetch observed cross-venue CLOB arbitrage episodes and persistence/survival telemetry."""
    data = await _client.aget_opportunities(
        sport=sport,
        status=status,
        limit=max(1, min(limit, 100)),
    )
    return _attach_access_note(
        {
            "summary": data.get("summary"),
            "returned": len(data.get("items") or []),
            "items": (data.get("items") or [])[:limit],
        }
    )


@mcp.tool()
async def get_whale_trades(
    min_notional_usd: float = 1000.0,
    limit: int = 10,
) -> str:
    """Fetch recent large whale trades across Kalshi and Polymarket."""
    data = await _client.aget_whales(
        min_notional_usd=max(100.0, min_notional_usd),
        limit=max(1, min(limit, 50)),
    )
    return _attach_access_note(
        {
            "returned": len(data.get("items") or []),
            "items": data.get("items") or [],
        }
    )


@mcp.tool()
async def verify_rule_snapshot(sha256: str) -> str:
    """Fetch immutable SHA-256 sealed venue settlement rulebook text for audit verification."""
    data = await _client.aget_rule_snapshot(sha256)
    return json.dumps(data, indent=2)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
