"""Command-line interface for quick Kalshi <-> Polymarket scans and fee checks."""

from __future__ import annotations

import argparse
import json
import sys

from arbedge_mcp.client import SIGNUP_URL, ArbEdgeClient
from arbedge_mcp.fees import compute_cross_venue_arb


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="arbedge",
        description="Kalshi <-> Polymarket US & Global arbitrage CLI powered by ArbEdge.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    us_p = sub.add_parser("us", help="Scan live CFTC-regulated Kalshi <-> Polymarket US pairs")
    us_p.add_argument("--category", default=None)
    us_p.add_argument("--tier", choices=("api_std", "api_promo", "retail"), default="api_std")
    us_p.add_argument("--positive-only", action="store_true")
    us_p.add_argument("--limit", type=int, default=15)

    us4_p = sub.add_parser(
        "us4",
        help="Scan live 4-venue CFTC US feed (Kalshi, Polymarket US, Novig, Crypto.com CDNA)",
    )
    us4_p.add_argument("--category", default=None)
    us4_p.add_argument(
        "--venue",
        choices=("kalshi", "polymarket_us", "novig", "cdna"),
        default=None,
    )
    us4_p.add_argument("--tier", choices=("api_std", "api_promo", "retail"), default="api_std")
    us4_p.add_argument("--positive-only", action="store_true")
    us4_p.add_argument("--limit", type=int, default=15)

    gl_p = sub.add_parser("global", help="Scan live Kalshi <-> Global Polymarket spreads")
    gl_p.add_argument("--sport", default=None)
    gl_p.add_argument("--limit", type=int, default=10)

    fee_p = sub.add_parser("fees", help="Compute exact cross-venue parabolic taker fees & ROI")
    fee_p.add_argument("kalshi_ask", type=float)
    fee_p.add_argument("poly_ask", type=float)
    fee_p.add_argument("--contracts", type=int, default=100)
    fee_p.add_argument("--venue", choices=("polymarket_us", "polymarket"), default="polymarket_us")
    fee_p.add_argument("--tier", choices=("api_std", "api_promo", "retail"), default="api_std")

    wh_p = sub.add_parser("whales", help="Show recent Kalshi + Polymarket whale trades")
    wh_p.add_argument("--min-usd", type=float, default=1000.0)
    wh_p.add_argument("--limit", type=int, default=10)

    args = parser.parse_args(argv)
    client = ArbEdgeClient()

    if args.cmd == "fees":
        calc = compute_cross_venue_arb(
            kalshi_ask=args.kalshi_ask,
            poly_ask=args.poly_ask,
            contracts=args.contracts,
            poly_venue=args.venue,
            poly_tier=args.tier,
        )
        print(json.dumps(calc.to_dict(), indent=2))
        return 0

    if args.cmd == "us":
        data = client.get_us_spreads(
            category=args.category,
            fee_tier=args.tier,
            only_positive=args.positive_only,
            limit=args.limit,
        )
        summary = data.get("summary") or {}
        print(
            f"ArbEdge CFTC US Feed: {summary.get('total_pairs', 0)} matched pairs "
            f"({summary.get('verified_rules_count', 0)} rule-verified)"
        )
        for it in data.get("items") or []:
            print(
                f"  [{str(it.get('category', '')).upper():6s}] "
                f"K={it.get('best_arb_kalshi_ask'):.3f} + P={it.get('best_arb_poly_ask'):.3f} | "
                f"net_std={it.get('net_edge_std_cents'):+.2f}c | "
                f"best_exec={it.get('best_exec_savings_cents'):.2f}c | "
                f"{str(it.get('event_title', ''))[:55]}"
            )
        if not client.api_key:
            print(f"\nTip: Unlock 250-2,500 pairs & CSV exports free at {SIGNUP_URL}")
        return 0

    if args.cmd == "us4":
        data = client.get_us_v2_spreads(
            category=args.category,
            venue=args.venue,
            fee_tier=args.tier,
            only_positive=args.positive_only,
            limit=args.limit,
        )
        summary = data.get("summary") or {}
        print(
            f"ArbEdge 4-Venue CFTC US Feed: {summary.get('total_markets', 0)} canonical markets "
            f"({summary.get('multi_venue_3plus_count', 0)} with 3+ venues)"
        )
        for it in data.get("items") or []:
            venues = ",".join(it.get("venues_quoted") or [])
            best_arb = it.get("best_arb") or {}
            net = best_arb.get("net_edge_cents")
            net_str = f"{float(net):+.2f}c" if net is not None else "n/a"
            savings = float(it.get("best_exec_savings_cents") or 0.0)
            print(
                f"  [{str(it.get('category', '')).upper():6s}] ({venues}) | "
                f"net={net_str} | best_exec={savings:.2f}c | "
                f"{str(it.get('event_title', ''))[:52]}"
            )
        if not client.api_key:
            print(f"\nTip: Unlock full 4-venue US catalog & CSV exports free at {SIGNUP_URL}")
        return 0

    if args.cmd == "global":
        data = client.get_global_spreads(sport=args.sport, limit=args.limit)
        print(f"ArbEdge Global Feed: {data.get('total', 0)} matched pairs")
        for it in data.get("items") or []:
            print(
                f"  [{str(it.get('sport', '')).upper():8s}] "
                f"spread={it.get('spread_cents', 0):.2f}c | "
                f"net={it.get('net_profit_cents', 0):+.2f}c | "
                f"{str(it.get('event_title', ''))[:55]}"
            )
        return 0

    if args.cmd == "whales":
        data = client.get_whales(min_notional_usd=args.min_usd, limit=args.limit)
        for it in data.get("items") or []:
            print(
                f"  [{str(it.get('venue', '')).upper():10s}] "
                f"${float(it.get('notional_usd', 0)):,.0f} | "
                f"{str(it.get('market_title') or it.get('market_id'))[:58]}"
            )
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
