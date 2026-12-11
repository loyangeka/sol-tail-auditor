#!/usr/bin/env python3
"""SOL-TAIL AUDITOR — Solana DEX pool survival audit powered by CoinGecko Analyst data.

Usage:
  python3 run_auditor.py --live            # fetch real data, save snapshot + artifacts
  python3 run_auditor.py --offline SNAP    # reproduce from a verified snapshot, no key needed
"""
import argparse, hashlib, html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from auditor import coingecko_client as cg
from auditor.metrics import audit_pool

def build(snap):
    rows = [audit_pool(p, snap["ohlcv"].get(p["attributes"]["address"], [])) for p in snap["pools"]]
    for r in rows:
        r["rpc_status"] = snap.get("rpc_status", {}).get(r["address"], "RPC_UNVERIFIED")
    rows.sort(key=lambda r: -r["survival_score"])
    return rows

def artifacts(snap, rows, outdir="output"):
    os.makedirs(outdir, exist_ok=True)
    report = {"fetched_at_utc": snap["fetched_at_utc"], "snapshot_sha256": snap["snapshot_sha256"],
              "source": "CoinGecko Analyst API (onchain trending/new pools, ohlcv/hour, coins/markets)",
              "pools": rows}
    raw = json.dumps(report, indent=1, sort_keys=True)
    report["report_sha256"] = hashlib.sha256(raw.encode()).hexdigest()
    with open(os.path.join(outdir, "audit_report.json"), "w") as f:
        json.dump(report, f, indent=1)
    top, wash = rows[0], [r for r in rows if r["label"] == "WASH_TRAP"]
    md = [f"# SOL-TAIL AUDITOR — Audit Summary", "",
          f"Data fetched (UTC): {snap['fetched_at_utc']}  ",
          f"Snapshot SHA-256: `{snap['snapshot_sha256']}`  ",
          f"Pools audited: {len(rows)} (Solana trending + new pools, CoinGecko Analyst API)", "",
          f"Highest survival score: **{top['name']}** — {top['survival_score']}/100 ({top['label']}), "
          f"reserve ${top['reserve_usd']:,.0f}, VLR {top['vlr_24h']}.",
          f"WASH_TRAP flagged: {len(wash)}" + (": " + ", ".join(
              f"{r['name']} (VLR {r['vlr_24h']})" for r in wash) if wash else "."), "",
          "| Pool | Score | Label | VLR 24h | Reserve USD | Max clip ≤2% USD | Wick index |",
          "|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['name']} | {r['survival_score']} | {r['label']} | {r['vlr_24h']} | "
                  f"{r['reserve_usd']:,.0f} | {r['max_safe_clip_2pct_usd']:,.0f} | {r['wick_trap_index']} |")
    md += ["", "Metrics: VLR = 24h volume / reserve (wash alert > 15); max clip = 1% of reserve "
           "(AMM impact ≤2%); wick index = mean upper-wick ratio of last 24 hourly candles; "
           "survival score 0–100 deterministic from VLR, reserve depth and wick index."]
    with open(os.path.join(outdir, "AUDIT_SUMMARY.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    wash_n = sum(1 for r in rows if r["label"] == "WASH_TRAP")
    verified = sum(1 for r in rows if r.get("rpc_status") == "RPC_VERIFIED")
    kpi = (f"<div class='card'><h3>Pools audited</h3><p class='score'>{len(rows)}</p></div>"
           f"<div class='card WASH_TRAP'><h3>WASH_TRAP flagged</h3><p class='score'>{wash_n}</p></div>"
           f"<div class='card SAFE_DEPTH'><h3>RPC verified</h3><p class='score'>{verified}</p></div>")
    cards = kpi + "".join(
        f"<div class='card {r['label']}'><h3>{html.escape(str(r['name']))}</h3>"
        f"<p class='score'>{r['survival_score']}<small>/100</small></p><p>{r['label']}</p>"
        f"<p>VLR {r['vlr_24h']} · Reserve ${r['reserve_usd']:,.0f}</p></div>" for r in rows[:6])
    trs = "".join(
        f"<tr data-label='{r['label']}'><td>{html.escape(str(r['name']))}</td><td>{r['survival_score']}</td>"
        f"<td>{r['label']}</td><td>{r['vlr_24h']}</td><td>${r['reserve_usd']:,.0f}</td>"
        f"<td>${r['max_safe_clip_2pct_usd']:,.0f}</td><td>{r['est_slippage_pct']['2500']}%</td>"
        f"<td>{r['wick_trap_index']}</td><td>{r.get('rpc_status','')}</td></tr>" for r in rows)
    page = f"""<!DOCTYPE html><html><head><meta charset='utf-8'><title>SOL-TAIL AUDITOR</title>
<style>body{{font-family:system-ui;background:#0b1020;color:#e8ecf8;margin:2rem}}
.card{{display:inline-block;background:#151c33;border-radius:12px;padding:1rem;margin:.4rem;min-width:180px}}
.WASH_TRAP{{outline:2px solid #e5484d}}.SAFE_DEPTH{{outline:2px solid #30a46c}}
.score{{font-size:2rem;margin:.2rem 0}}table{{border-collapse:collapse;width:100%}}
td,th{{padding:.45rem .6rem;border-bottom:1px solid #26304d;text-align:left}}
button{{background:#26304d;color:#fff;border:0;border-radius:8px;padding:.4rem .8rem;margin:.2rem;cursor:pointer}}</style>
</head><body><h1>SOL-TAIL AUDITOR</h1>
<p>Solana DEX pool survival audit · CoinGecko Analyst data · {snap['fetched_at_utc']} UTC<br>
Snapshot SHA-256 <code>{snap['snapshot_sha256']}</code></p><div>{cards}</div>
<p><input id='q' placeholder='Search token…' oninput="q(this.value)" style='padding:.45rem;border-radius:8px;border:1px solid #26304d;background:#151c33;color:#fff'></p>
<p><button onclick="f('')">All</button><button onclick="f('SAFE_DEPTH')">SAFE_DEPTH</button>
<button onclick="f('THIN_ALPHA')">THIN_ALPHA</button><button onclick="f('HIGH_SLIPPAGE')">HIGH_SLIPPAGE</button>
<button onclick="f('WASH_TRAP')">WASH_TRAP</button></p>
<table><tr><th>Pool</th><th>Score</th><th>Label</th><th>VLR 24h</th><th>Reserve</th><th>Max clip ≤2%</th><th>Slip $2.5k</th><th>Wick</th><th>RPC</th></tr>{trs}</table>
<script>function q(v){{document.querySelectorAll('tr[data-label]').forEach(r=>r.style.display=r.textContent.toLowerCase().includes(v.toLowerCase())?'':'none')}}
function f(l){{document.querySelectorAll('tr[data-label]').forEach(r=>r.style.display=(!l||r.dataset.label==l)?'':'none')}}</script>
</body></html>"""
    with open(os.path.join(outdir, "dashboard.html"), "w") as f:
        f.write(page)
    return report

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--offline")
    args = ap.parse_args()
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    if args.live:
        snap = cg.fetch_live()
        print("snapshot saved:", cg.save_snapshot(snap))
    elif args.offline:
        snap = cg.load_snapshot(args.offline)
    else:
        ap.error("choose --live or --offline SNAPSHOT")
    rows = build(snap)
    print(f"{'POOL':<22}{'SCORE':>6}  {'LABEL':<14}{'VLR':>8}{'RESERVE $':>14}{'CLIP $':>12}{'SLIP2.5K':>9}{'WICK':>8}  RPC")
    for r in rows:
        print(f"{str(r['name'])[:21]:<22}{r['survival_score']:>6}  {r['label']:<14}"
              f"{str(r['vlr_24h']):>8}{r['reserve_usd']:>14,.0f}{r['max_safe_clip_2pct_usd']:>12,.0f}"
              f"{str(r['est_slippage_pct']['2500'])+'%':>9}{str(r['wick_trap_index']):>8}  {r.get('rpc_status','')}")
    report = artifacts(snap, rows)
    print("report_sha256:", report["report_sha256"])

if __name__ == "__main__":
    main()
