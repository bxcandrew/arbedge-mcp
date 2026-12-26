# arbedge-mcp

Official **Model Context Protocol (MCP) server**, **CLI**, and **Python SDK** for **Kalshi <-> Polymarket US (CFTC-regulated)** and **Global Polymarket** prediction-market intelligence, powered by [ArbEdge](https://getarbedge.com).

Give Claude Desktop, Cursor, Windsurf, Antigravity, or your own Python scripts live access to:

- **1,000+ CFTC-regulated Kalshi <-> Polymarket US pairs** (NFL, NBA, NHL, CFB, EPL, player props, weather) with exact dual-parabolic taker fee math (`0.07` Kalshi + `0.0695` API / `70%` promo rebate / `0.11` Retail Polymarket US)
- **2,800+ Global Kalshi <-> Polymarket.com pairs** with Best-Execution line shopping
- **Offline Kalshi & Polymarket US fee calculator** (exact cent-rounded parabolic formulas)
- **Live Whale Trades** across Kalshi and Polymarket
- **SHA-256 Sealed Settlement Rulebook Verification** to catch overtime, DNP, and 90-minute rule traps before you trade

Works immediately out of the box with zero signup for live preview scans. Create a free account at **[getarbedge.com](https://getarbedge.com/login?mode=register)** to unlock 250-2,500 pairs, CSV exports, and custom alerts.

---

## Quick Install

```bash
pip install git+https://github.com/bxcandrew/arbedge-mcp.git
```

Or with `uvx` (zero install):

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

### Available MCP Tools

| Tool | What it does |
|---|---|
| `scan_us_regulated_spreads` | Live CFTC-regulated Kalshi <-> Polymarket US spreads, Best-Execution savings, and rule verification |
| `scan_global_spreads` | Live Kalshi <-> Polymarket.com spreads and Best-Execution line shopping |
| `calculate_arb_fees` | Exact offline Kalshi + Polymarket US/Global parabolic fee and net ROI calculator |
| `get_live_opportunities` | Observed CLOB arbitrage windows and persistence/survival stats |
| `get_whale_trades` | Real-time large trades across Kalshi and Polymarket |
| `verify_rule_snapshot` | Fetch sealed SHA-256 venue settlement rulebook text |

---

## CLI Usage

```bash
# Calculate exact Kalshi + Polymarket US dual-parabolic fees offline
arbedge fees 0.45 0.48 --contracts 100 --venue polymarket_us --tier api_std

# Scan live CFTC-regulated Kalshi <-> Polymarket US pairs
arbedge us --category nfl --limit 15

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

# 2) Live Kalshi <-> Polymarket US regulated feed
client = ArbEdgeClient()  # or ArbEdgeClient(api_key="ae_live_...")
us = client.get_us_spreads(category="nba", fee_tier="api_std", limit=20)
for pair in us["items"][:5]:
    print(pair["event_title"], pair["net_edge_std_cents"], "cents net")
```

---

## Links

- **Live Terminal:** [getarbedge.com/scanner](https://getarbedge.com/scanner)
- **CFTC US Regulated Feed:** [getarbedge.com/us-regulated](https://getarbedge.com/us-regulated)
- **REST & SSE API Docs:** [getarbedge.com/developers](https://getarbedge.com/developers)
- **Free Account & API Keys:** [getarbedge.com/login?mode=register](https://getarbedge.com/login?mode=register)

## License

MIT
