---
name: "stocks"
description: "Retrieve read-only timestamped stock quotes, company/ticker identification, historical OHLCV, comparisons and crypto prices from an authorized market-data connector or documented source. Validate exchange/currency and freshness; no trading or brokerage actions."
license: "MIT"
compatibility: "Open Agent Skills format for Codex, Claude Code, Gemini CLI, Cursor, OpenCode, GitHub Copilot, and compatible hosts. Runtime tools are listed in Prerequisites."
metadata:
  author: "Broville"
  version: "2.0.1"
  platforms: "[\"linux\"]"
  triggers: "[\"User asks for a current stock price or ticker quote\",\"User wants to look up a ticker symbol by company name\",\"User requests OHLCV history or performance over a date range\",\"User wants to compare several tickers side by side\",\"User asks for cryptocurrency prices (BTC, ETH, SOL, etc.)\"]"
  inputs: "[{\"name\":\"instrument_scope\",\"description\":\"Ticker/company, exchange, quote/period and authorized source\",\"required\":true}]"
  outputs: "[{\"name\":\"market_data\",\"description\":\"Timestamped quote/history/comparison and explicit data delays\"}]"
  tags: "[\"market-data\",\"quotes\",\"financial-research\"]"
  related-skills: "[\"dcf-model\",\"3-statement-model\"]"
---

# Stocks

## Description

Retrieve market data for quotes, ticker searches, historical OHLCV, comparisons and cryptocurrency. A data source may provide delayed or incomplete prices; do not imply real-time quotes unless its metadata proves freshness. This package has no bundled market-data executable.

## Prerequisites

- An authorized market-data connector, exchange or issuer source, or documented provider API available to the user. Verify current access, cost, terms, timezone and currency. No automatic accounts or new API keys.
- User-requested ticker, venue or company; period and adjusted/unadjusted basis if relevant.

## Steps

1. Resolve ticker/exchange/currency; distinguish similarly named securities, share classes and crypto pairs.
2. Query the authorized provider with only required fields. For historical data record date interval, timeframe, adjustment policy and timezone; distinguish dividend/split-adjusted series from raw OHLC.
3. Record source, retrieval time, quote time, market session, currency and delayed/stale status. Do not silently scrape undocumented endpoints, bypass a provider's controls, combine incompatible feeds or substitute a paid service.
4. For comparisons use matching time ranges, trading-day calendars, quote currencies and adjustment method. Calculate returns from the same basis, preserving gaps and corporate actions.
5. Present a concise result with actual data and uncertainty. If price unavailable, report it rather than inventing or showing a stale number as current.

## Pitfalls

- A static search result or last close is not a current executable quote.
- OHLC labels, price scale, timezone and adjustment conventions vary across vendors.
- Fundamental metrics can be missing or delayed. Do not backfill from a second source without clearly identifying it.
- Never place an order or imply personalized investment advice; user handles any financial transaction.

## Verification

- Symbol and exchange match requested instrument. Source/time/currency present for each quote.
- For historical fixture, assert chronological unique rows, nonnegative volume, low ≤ open/close ≤ high, and explicitly handle gaps.
- Recalculate one comparison from raw input and check consistent denominator. If live data could not be accessed, do not claim a live result.

## Cross-References

`dcf-model`, `3-statement-model`; [SEC EDGAR company data](https://www.sec.gov/edgar/sec-api-documentation) is filing data, not a price feed.
