# arbedge-mcp

[![arbedge-mcp MCP server](https://glama.ai/mcp/servers/@bxcandrew/arbedge-mcp/badge)](https://glama.ai/mcp/servers/bxcandrew/arbedge-mcp)

Official **Model Context Protocol (MCP) server**, **CLI**, and **Python SDK** for **4-venue CFTC US-regulated prediction markets** (**Kalshi**, **Polymarket US**, **Novig**, and **Crypto.com CDNA**) plus **Global Polymarket**, powered by [ArbEdge](https://getarbedge.com).

Give Claude Desktop, Cursor, Windsurf, Antigravity, or your own Python scripts live access to:

- **4-Venue CFTC US Regulated Feed (`Kalshi`, `Polymarket US`, `Novig`, `Crypto.com CDNA`)** across NFL, NBA, NHL, CFB, CBB, EPL, player props, and weather with exact parabolic taker fees (`0.07` Kalshi, `0.0695` API / `70%` promo rebate / `0.11` Retail Polymarket US, Novig, and CDNA)
- **2,800+ Global Kalshi <-> Polymarket.com pairs** with Best-Execution line shopping
- **Offline Kalshi & Polymarket US fee calculator** (exact cent-rounded parabolic formulas)
- **Live Whale Trades** across Kalshi and Polymarket
- **SHA-256 Sealed Settlement Rulebook Verification** to catch overtime, Participation Protection, DNP, and 90-minute rule traps before you trade

Works immediately out of the box with zero signup for live preview scans. Create a free account at **[getarbedge.com](https://getarbedge.com/login?mode=register)** to unlock full catalog depth, CSV exports, and custom alerts.

---

## Quick Install

```bash
pip install git+https://github.com/bxcandrew/arbedge-mcp.git
```

Or run with `uvx` (zero install):

```bash
uvx --from git+https://github.com/bxcandrew/arbedge-mcp.git arbedge-mcp
```

---

## MCP Configuration (Claude Desktop, Cursor, Antigravity)

Add this block to your MCP client config (`claude_desktop_config.json`, `.cursor/mcp.json`, etc.):

```json
{
  "mcpServers": {
    "arbedge": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/bxcandrew/arbedge-mcp.git",
        "arbedge-mcp"
      ],
      "env": {
        "ARBEDGE_API_KEY": ""
      }
    }
  }
}
```

Leave `ARBEDGE_API_KEY` empty for instant public previews, or grab a free/Pro key at [getarbedge.com/account](https://getarbedge.com/account) for full catalog depth and higher rate limits.

### Available MCP Tools (8 Tools)

| Tool | What it does |
|---|---|
| `scan_us_4venue_spreads` | Live 4-venue CFTC US spreads & Best Execution across Kalshi, Polymarket US, Novig, and Crypto.com CDNA |
| `get_us_4venue_status` | Live market counts and feed health across all 4 CFTC US exchanges |
| `scan_us_regulated_spreads` | Live CFTC-regulated Kalshi <-> Polymarket US spreads, Best-Execution savings, and rule verification |
| `scan_global_spreads` | Live Kalshi <-> Polymarket.com spreads and Best-Execution line shopping |
| `calculate_arb_fees` | Exact offline Kalshi + Polymarket US/Global parabolic fee and net ROI calculator |
| `get_live_opportunities` | Observed CLOB arbitrage windows and persistence/survival stats |
| `get_whale_trades` | Real-time large trades across Kalshi and Polymarket |
| `verify_rule_snapshot` | Fetch sealed SHA-256 venue settlement rulebook text |

---

## CLI Usage

```bash
# Scan live 4-venue CFTC US markets (Kalshi, Polymarket US, Novig, Crypto.com CDNA)
arbedge us4 --category nba --limit 15

# Filter 4-venue US feed to markets quoted on Novig or Crypto.com CDNA
arbedge us4 --venue novig --limit 15
arbedge us4 --venue cdna --limit 15

# Calculate exact Kalshi + Polymarket US dual-parabolic fees offline
arbedge fees 0.45 0.48 --contracts 100 --venue polymarket_us --tier api_std

# Scan Global Kalshi <-> Polymarket spreads
arbedge global --sport NBA --limit 10

# Check recent whale trades
arbedge whales --min-usd 2500
```

---

## Python SDK Usage

```python
from arbedge_mcp import ArbEdgeClient, compute_cross_venue_arb

# 1) Offline exact dual-parabolic fee calculator
calc = compute_cross_venue_arb(
    kalshi_ask=0.45,
    poly_ask=0.48,
    contracts=100,
    poly_venue="polymarket_us",
    poly_tier="api_std",
)
print(f"Net profit: ${calc.net_profit_usd:+.2f} ({calc.net_roi_pct:+.2f}% ROI)")

# 2) Live 4-venue CFTC US regulated feed (Kalshi, Poly US, Novig, CDNA)
client = ArbEdgeClient()  # or ArbEdgeClient(api_key="ae_live_...")
us4 = client.get_us_v2_spreads(category="nba", fee_tier="api_std", limit=20)
for mkt in us4["items"][:5]:
    print(mkt["event_title"], mkt["venues_quoted"], mkt["best_exec_savings_cents"], "c saved")
```

---

## Try Online on Glama

You can inspect all 8 tools, view the live server quality score, or test `arbedge-mcp` directly in your browser using [MCP Inspector](https://glama.ai/mcp/inspector) on the [Glama MCP Server Listing](https://glama.ai/mcp/servers/bxcandrew/arbedge-mcp).

---

## Live Exchange Guides & Tools

- **Live 4-Venue CFTC US Scanner:** [getarbedge.com/us-regulated](https://getarbedge.com/us-regulated)
- **Novig vs Kalshi Guide:** [getarbedge.com/novig-vs-kalshi](https://getarbedge.com/novig-vs-kalshi)
- **Polymarket US vs Kalshi Guide:** [getarbedge.com/polymarket-us-vs-kalshi](https://getarbedge.com/polymarket-us-vs-kalshi)
- **Crypto.com CDNA vs Kalshi Guide:** [getarbedge.com/crypto-com-vs-kalshi](https://getarbedge.com/crypto-com-vs-kalshi)
- **Fee & Line-Shop Calculator:** [getarbedge.com/calculator](https://getarbedge.com/calculator)
- **REST & SSE API Docs:** [getarbedge.com/developers](https://getarbedge.com/developers)
- **Free Account & API Keys:** [getarbedge.com/login?mode=register](https://getarbedge.com/login?mode=register)

## License

MIT
