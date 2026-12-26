"""ArbEdge MCP server, CLI, and Python SDK for Kalshi <-> Polymarket prediction markets."""

from arbedge_mcp.client import ArbEdgeClient
from arbedge_mcp.fees import (
    ArbCalculation,
    compute_cross_venue_arb,
    kalshi_fee,
    polymarket_us_fee,
)

__all__ = [
    "ArbCalculation",
    "ArbEdgeClient",
    "compute_cross_venue_arb",
    "kalshi_fee",
    "polymarket_us_fee",
]
__version__ = "0.1.0"
