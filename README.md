# SOL-TAIL AUDITOR

A Solana DEX pool survival auditor powered by the CoinGecko Analyst API.
Built for the Superteam × CoinGecko "Long Tail" hackathon — Trading & Financial Markets track.

## The problem
Trending Solana pools mix deep, tradeable markets with wash-traded traps:
pools whose 24h volume is dozens of times their actual reserve, where a
modest order eats double-digit price impact. SOL-TAIL AUDITOR scans
CoinGecko on-chain trending + new pools and scores each pool's survival
quality with deterministic, reproducible metrics.

## Metrics (all deterministic, no black box)
- **VLR 24h** = 24h volume / reserve. `WASH_ALERT` when > 15.
- **Max safe clip (≤2% impact)** = 1% of reserve (constant-product AMM bound).
- **Wick trap index** = mean upper-wick ratio `(high − max(open,close)) / (high − low)`
  over the last 24 hourly OHLCV candles — repeated dump signature.
- **Survival score 0–100** + label: `SAFE_DEPTH`, `THIN_ALPHA`,
  `HIGH_SLIPPAGE`, `WASH_TRAP`.

## CoinGecko API usage
Analyst plan endpoints (verified live, HTTP 200):
`onchain/networks/solana/trending_pools`, `onchain/networks/solana/new_pools`,
`onchain/networks/solana/pools/{address}/ohlcv/hour`,
`coins/markets?category=solana-ecosystem`. Data by CoinGecko.

## Run it (one line)
```bash
COINGECKO_API_KEY=your_key python3 run_auditor.py --live
```
No key? Reproduce the exact published result from the verified snapshot:
```bash
python3 run_auditor.py --offline snapshots/snapshot-2026-12-11T094315Z.json
```
Pure Python stdlib (`urllib`), peak RAM measured 23.9 MB. Outputs land in
`output/`: `audit_report.json` (with SHA-256), `AUDIT_SUMMARY.md`,
`dashboard.html` (single self-contained file, filterable table + risk cards).

## Real example output (V2, live snapshot 11 Dec 2026 09:43 UTC, 18 pools)
```
POOL                   SCORE  LABEL              VLR     RESERVE $  SLIP $2.5K
WETH / SOL              81.2  SAFE_DEPTH       1.624     3,465,140      0.144%
CASH / USDC             80.8  SAFE_DEPTH       1.381     2,672,662      0.187%
CATE / SOL              75.8  SAFE_DEPTH       0.366     1,191,666      0.418%
TWO / SOL               30.6  WASH_TRAP       45.685        68,390      6.813%
bob / SOL               19.6  WASH_TRAP      109.340        23,276     17.683%
```
6 of 18 pools flagged `WASH_TRAP`; 5 pool accounts verified on-chain via
Solana mainnet `getAccountInfo` (`RPC_VERIFIED`). V2 score is continuous
(log-scale reserve depth, h1/h6/h24 volume consistency, wick index, hourly
volatility) with estimated slippage for $500 / $2,500 / $10,000 orders.
Reproduce exactly, no key needed:
`python3 run_auditor.py --offline snapshots/snapshot-2026-12-11T094315Z.json`
Full table in `output/AUDIT_SUMMARY.md`; report SHA-256
`eca3b0f50abb17c13fa3144dd4564a42955b315bf8018f732a59a616d34cde9b`.

## Solana usage
Pools audited are Solana DEX pools (Raydium/Orca-class AMMs via CoinGecko
on-chain data); pool addresses are included in `audit_report.json` for
on-chain verification via any Solana explorer/RPC.
