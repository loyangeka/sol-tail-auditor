"""Deterministic quantitative metrics for Solana DEX pools. No I/O, no randomness.
V2: continuous 1-decimal survival score — no pile-up at 100."""
import math

def vlr_24h(volume_h24_usd, reserve_usd):
    return volume_h24_usd / reserve_usd if reserve_usd else None

def max_safe_clip_2pct(reserve_usd):
    return 0.01 * reserve_usd

def est_slippage_pct(order_usd, reserve_usd):
    """Constant-product AMM: one side ~= reserve/2; impact = x/(side+x)."""
    side = reserve_usd / 2
    return round(100 * order_usd / (side + order_usd), 3) if side else None

def wick_trap_index(candles):
    ratios = []
    for c in candles[-24:]:
        _, o, h, l, cl, *_ = c
        if h - l > 0:
            ratios.append((h - max(o, cl)) / (h - l))
    return sum(ratios) / len(ratios) if ratios else None

def hourly_volatility(candles):
    closes = [c[4] for c in candles[-24:] if c[4] > 0]
    if len(closes) < 3:
        return None
    rets = [math.log(closes[i] / closes[i-1]) for i in range(1, len(closes))]
    mean = sum(rets) / len(rets)
    return math.sqrt(sum((r - mean) ** 2 for r in rets) / len(rets))

def volume_consistency(vol):
    """1.0 = perfectly steady flow; lower = spike-driven. vol: dict h1/h6/h24 USD."""
    h1, h6, h24 = (float(vol.get(k) or 0) for k in ("h1", "h6", "h24"))
    if h24 <= 0:
        return 0.0
    expected_h1, expected_h6 = h24 / 24, h24 / 4
    dev = (abs(h1 - expected_h1) / (expected_h1 + 1) + abs(h6 - expected_h6) / (expected_h6 + 1)) / 2
    return round(1 / (1 + dev), 4)

def survival_score(vlr, reserve_usd, wick, consistency, volatility):
    # Depth: log-scale, $10k -> ~0, $3M -> full 30 pts
    depth = 30 * max(0.0, min(1.0, (math.log10(max(reserve_usd, 1)) - 4) / 2.8))
    # VLR health: peak near 0.5-2, decays both ways, hard decay past wash zone
    if vlr is None:
        vlr_pts = 0.0
    elif vlr <= 2:
        vlr_pts = 30 - 4 * abs(math.log2(max(vlr, 0.01) / 1.0))
    else:
        vlr_pts = max(0.0, 26 - 9 * math.log2(vlr / 2))
    wick_pts = 15 * (1 - min(wick, 0.6) / 0.6) if wick is not None else 5.0
    cons_pts = 15 * consistency
    vol_pts = 10 * max(0.0, 1 - (volatility or 0) / 0.15)
    return round(max(0.0, min(100.0, depth + vlr_pts + wick_pts + cons_pts + vol_pts)), 1)

def label_for(score, vlr, reserve_usd):
    if vlr is not None and vlr > 15:
        return "WASH_TRAP"
    if reserve_usd < 25_000:
        return "HIGH_SLIPPAGE"
    if score >= 70:
        return "SAFE_DEPTH"
    return "THIN_ALPHA"

def audit_pool(pool, candles):
    a = pool["attributes"]
    vol = a.get("volume_usd") or {}
    v24 = float(vol.get("h24") or 0)
    reserve = float(a.get("reserve_in_usd") or 0)
    vlr = vlr_24h(v24, reserve)
    wick = wick_trap_index(candles) if candles else None
    cons = volume_consistency(vol)
    volat = hourly_volatility(candles) if candles else None
    score = survival_score(vlr, reserve, wick, cons, volat)
    return {
        "name": a.get("name"), "address": a.get("address"),
        "volume_h24_usd": round(v24, 2), "reserve_usd": round(reserve, 2),
        "vlr_24h": round(vlr, 3) if vlr is not None else None,
        "wash_alert": bool(vlr is not None and vlr > 15.0),
        "max_safe_clip_2pct_usd": round(max_safe_clip_2pct(reserve), 2),
        "est_slippage_pct": {str(x): est_slippage_pct(x, reserve) for x in (500, 2500, 10000)},
        "wick_trap_index": round(wick, 4) if wick is not None else None,
        "volume_consistency": cons,
        "hourly_volatility": round(volat, 4) if volat is not None else None,
        "survival_score": score,
        "label": label_for(score, vlr, reserve),
    }
