"""Async/sync Python client for the ArbEdge prediction-market intelligence API."""

from __future__ import annotations

import os
from typing import Any

import httpx

DEFAULT_BASE_URL = "https://getarbedge.com"
SIGNUP_URL = "https://getarbedge.com/login?mode=register"


class ArbEdgeClient:
    """Thin client wrapping ArbEdge's public and authenticated REST endpoints.

    Works out of the box without an API key for live preview scans (top 25 CFTC US pairs,
    top 5 Global spreads, live whale flow, and SHA-256 rule snapshots). Pass an ``api_key``
    (or set ``ARBEDGE_API_KEY``) from https://getarbedge.com/account to unlock higher limits,
    CSV exports, and real-time SSE streams.
    """

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 15.0,
    ) -> None:
        self.base_url = (base_url or os.getenv("ARBEDGE_BASE_URL") or DEFAULT_BASE_URL).rstrip(
            "/"
        )
        self.api_key = (
            api_key if api_key is not None else os.getenv("ARBEDGE_API_KEY", "")
        ).strip()
        self.timeout = timeout

    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/json",
            "User-Agent": "arbedge-mcp/0.2.0",
        }
        if self.api_key:
            headers["X-API-Key"] = self.api_key
        return headers

    async def _aget(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        clean = {k: v for k, v in (params or {}).items() if v is not None}
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            resp = await client.get(f"{self.base_url}{path}", params=clean, headers=self._headers())
            resp.raise_for_status()
            return dict(resp.json())

    def _get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        clean = {k: v for k, v in (params or {}).items() if v is not None}
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.get(f"{self.base_url}{path}", params=clean, headers=self._headers())
            resp.raise_for_status()
            return dict(resp.json())

    # --- Async methods (used by MCP server) ---

    async def aget_us_spreads(
        self,
        *,
        category: str | None = None,
        fee_tier: str = "api_std",
        only_positive: bool = False,
        sort_by: str = "net_edge",
        limit: int = 25,
    ) -> dict[str, Any]:
        return await self._aget(
            "/api/v1/us-feed/spreads",
            {
                "category": category,
                "fee_tier": fee_tier,
                "only_positive": str(only_positive).lower(),
                "sort_by": sort_by,
                "limit": limit,
            },
        )

    async def aget_us_v2_spreads(
        self,
        *,
        category: str | None = None,
        fee_tier: str = "api_std",
        venue: str | None = None,
        only_positive: bool = False,
        limit: int = 25,
    ) -> dict[str, Any]:
        """Fetch live 4-venue CFTC US spreads (Kalshi, Polymarket US, Novig, Crypto.com CDNA)."""
        return await self._aget(
            "/api/v2/us-feed/spreads",
            {
                "category": category,
                "fee_tier": fee_tier,
                "venue": venue,
                "only_positive": str(only_positive).lower(),
                "limit": limit,
            },
        )

    async def aget_us_v2_status(self) -> dict[str, Any]:
        """Fetch live 4-venue CFTC US venue health and market cache counts."""
        return await self._aget("/api/v2/us-feed/status")

    async def aget_global_spreads(
        self,
        *,
        sport: str | None = None,
        sort_by: str = "edge",
        limit: int = 10,
    ) -> dict[str, Any]:
        return await self._aget(
            "/api/v1/spreads",
            {"sport": sport, "sort_by": sort_by, "limit": limit},
        )

    async def aget_opportunities(
        self,
        *,
        sport: str | None = None,
        status: str = "all",
        limit: int = 20,
    ) -> dict[str, Any]:
        return await self._aget(
            "/api/v1/opportunities",
            {"sport": sport, "status": status, "limit": limit},
        )

    async def aget_whales(
        self,
        *,
        min_notional_usd: float = 500.0,
        limit: int = 10,
    ) -> dict[str, Any]:
        return await self._aget(
            "/api/v1/whales",
            {"min_notional_usd": min_notional_usd, "limit": limit},
        )

    async def aget_rule_snapshot(self, sha256: str) -> dict[str, Any]:
        return await self._aget(f"/api/v1/opportunities/rule-snapshots/{sha256.strip().lower()}")

    async def aget_universe_summary(self) -> dict[str, Any]:
        return await self._aget("/api/v1/transparency/universe", {"include_pairs": "false"})

    # --- Sync convenience methods (for scripts & CLI) ---

    def get_us_spreads(
        self,
        *,
        category: str | None = None,
        fee_tier: str = "api_std",
        only_positive: bool = False,
        sort_by: str = "net_edge",
        limit: int = 25,
    ) -> dict[str, Any]:
        return self._get(
            "/api/v1/us-feed/spreads",
            {
                "category": category,
                "fee_tier": fee_tier,
                "only_positive": str(only_positive).lower(),
                "sort_by": sort_by,
                "limit": limit,
            },
        )

    def get_us_v2_spreads(
        self,
        *,
        category: str | None = None,
        fee_tier: str = "api_std",
        venue: str | None = None,
        only_positive: bool = False,
        limit: int = 25,
    ) -> dict[str, Any]:
        """Sync fetch for live 4-venue CFTC US spreads (Kalshi, Poly US, Novig, CDNA)."""
        return self._get(
            "/api/v2/us-feed/spreads",
            {
                "category": category,
                "fee_tier": fee_tier,
                "venue": venue,
                "only_positive": str(only_positive).lower(),
                "limit": limit,
            },
        )

    def get_us_v2_status(self) -> dict[str, Any]:
        """Sync fetch for live 4-venue CFTC US venue health and market counts."""
        return self._get("/api/v2/us-feed/status")

    def get_global_spreads(
        self,
        *,
        sport: str | None = None,
        sort_by: str = "edge",
        limit: int = 10,
    ) -> dict[str, Any]:
        return self._get(
            "/api/v1/spreads",
            {"sport": sport, "sort_by": sort_by, "limit": limit},
        )

    def get_whales(self, *, min_notional_usd: float = 500.0, limit: int = 10) -> dict[str, Any]:
        return self._get("/api/v1/whales", {"min_notional_usd": min_notional_usd, "limit": limit})
