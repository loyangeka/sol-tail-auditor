# SOL-TAIL AUDITOR — Audit Summary

Data fetched (UTC): 2026-12-11T09:43:15Z  
Snapshot SHA-256: `f1e002225e9788b6580ea41f3023fc0dc68a9310a6f12a4e700a3e23087dec16`  
Pools audited: 18 (Solana trending + new pools, CoinGecko Analyst API)

Highest survival score: **WETH / SOL** — 81.2/100 (SAFE_DEPTH), reserve $3,465,140, VLR 1.624.
WASH_TRAP flagged: 6: TWO / SOL (VLR 45.685), MOONCAT / WBTC (VLR 71.148), BITPE / SOL (VLR 30.136), QEPE / WBTC (VLR 41.91), Poppy / SOL (VLR 20.084), bob / SOL (VLR 109.34)

| Pool | Score | Label | VLR 24h | Reserve USD | Max clip ≤2% USD | Wick index |
|---|---|---|---|---|---|---|
| WETH / SOL | 81.2 | SAFE_DEPTH | 1.624 | 3,465,140 | 34,651 | 0.354 |
| CASH / USDC | 80.8 | SAFE_DEPTH | 1.381 | 2,672,662 | 26,727 | 0.338 |
| CATE / SOL | 75.8 | SAFE_DEPTH | 0.366 | 1,191,666 | 11,917 | 0.314 |
| CLAUDIA / SOL | 75.3 | SAFE_DEPTH | 1.745 | 471,911 | 4,719 | 0.2197 |
| USELESS / SOL | 73.6 | SAFE_DEPTH | 0.146 | 2,140,744 | 21,407 | 0.2257 |
| STONK / SOL | 73.5 | SAFE_DEPTH | 1.453 | 899,734 | 8,997 | 0.3022 |
| TripleT / SOL | 70.6 | SAFE_DEPTH | 0.876 | 256,149 | 2,561 | 0.2369 |
| FUNNY / SOL | 55.8 | THIN_ALPHA | 1.905 | 41,843 | 418 | 0.2102 |
| PINO / SOL | 53.9 | THIN_ALPHA | 3.897 | 80,416 | 804 | 0.2858 |
| ETCHY / SOL | 52.7 | THIN_ALPHA | 5.406 | 203,263 | 2,033 | 0.3074 |
| LDR / SOL | 32.7 | THIN_ALPHA | 8.069 | 25,328 | 253 | 0.2817 |
| Punch / SOL | 30.7 | THIN_ALPHA | 13.333 | 523,037 | 5,230 | 0.2443 |
| TWO / SOL | 29.5 | WASH_TRAP | 45.685 | 68,390 | 684 | 0.2537 |
| MOONCAT / WBTC | 28.4 | WASH_TRAP | 71.148 | 60,569 | 606 | 0.2285 |
| BITPE / SOL | 27.2 | WASH_TRAP | 30.136 | 86,821 | 868 | 0.3909 |
| QEPE / WBTC | 25.2 | WASH_TRAP | 41.91 | 45,539 | 455 | 0.3085 |
| Poppy / SOL | 23.8 | WASH_TRAP | 20.084 | 52,353 | 524 | 0.3871 |
| bob / SOL | 19.6 | WASH_TRAP | 109.34 | 23,276 | 233 | 0.3312 |

Metrics: VLR = 24h volume / reserve (wash alert > 15); max clip = 1% of reserve (AMM impact ≤2%); wick index = mean upper-wick ratio of last 24 hourly candles; survival score 0–100 deterministic from VLR, reserve depth and wick index.
