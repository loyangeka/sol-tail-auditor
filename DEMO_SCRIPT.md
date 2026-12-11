# Video demo ≤3 menit (rekam layar HP)
0:00-0:20 Masalah: pool trending Solana campur wash-trap; volume 100x reserve.
0:20-0:50 Jalankan: COINGECKO_API_KEY=... python3 run_auditor.py --live — tabel 18 pool muncul.
0:50-1:40 Sorot WETH/SOL 81.2 SAFE_DEPTH vs bob/SOL 19.6 WASH_TRAP VLR 109, slippage $2.500 = 17,7%.
1:40-2:20 Buka dashboard.html: filter WASH_TRAP, cari token, kartu KPI + RPC_VERIFIED.
2:20-2:50 Reproduksibilitas: run --offline snapshot, SHA-256 sama persis tanpa API key.
2:50-3:00 Penutup: data CoinGecko Analyst, metrik deterministik, repo publik.
