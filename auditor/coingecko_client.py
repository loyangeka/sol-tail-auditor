"""CoinGecko Analyst API client. Pure urllib, <100 MB RAM, no browser.

Key sources, in order:
1. COINGECKO_API_KEY environment variable (what judges use with their own key).
2. Muse Secure Vault surrogate (custom.coingecko) when running on Freya's VM.
"""
import hashlib, json, os, sys, time, urllib.request

BASE = "https://pro-api.coingecko.com/api/v3"

def _get(path):
    req = urllib.request.Request(BASE + path, headers={"Accept": "application/json"})
    key = os.environ.get("COINGECKO_API_KEY")
    if key:
        req.add_header("x-cg-pro-api-key", key)
    else:
        sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
        from dynamic_credentials import add_surrogate_to_request
        os.environ.setdefault("http_proxy", "http://127.0.0.1:18080")
        os.environ.setdefault("https_proxy", "http://127.0.0.1:18080")
        add_surrogate_to_request(req, "custom.coingecko",
                                 allowed_hosts=["pro-api.coingecko.com", "api.coingecko.com"])
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

def fetch_live(n_pools=18):
    trending = _get("/onchain/networks/solana/trending_pools")
    new = _get("/onchain/networks/solana/new_pools")
    markets = _get("/coins/markets?vs_currency=usd&category=solana-ecosystem&per_page=10")
    pools, seen = [], set()
    for src in (trending, new):
        for p in src.get("data", []):
            addr = p["attributes"]["address"]
            if addr not in seen:
                seen.add(addr); pools.append(p)
    pools = pools[:n_pools]
    ohlcv = {}
    for p in pools:
        addr = p["attributes"]["address"]
        try:
            d = _get(f"/onchain/networks/solana/pools/{addr}/ohlcv/hour?limit=24")
            ohlcv[addr] = d["data"]["attributes"]["ohlcv_list"]
        except Exception:
            ohlcv[addr] = []
        time.sleep(0.25)  # stay far below 500 RPM Analyst limit
    from auditor.rpc_verify import verify_pool
    rpc = {p["attributes"]["address"]: verify_pool(p["attributes"]["address"]) for p in pools[:5]}
    snap = {"rpc_status": rpc, "fetched_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "pools": pools, "ohlcv": ohlcv, "markets": markets}
    raw = json.dumps(snap, sort_keys=True).encode()
    snap["snapshot_sha256"] = hashlib.sha256(raw).hexdigest()
    return snap

def save_snapshot(snap, directory="snapshots"):
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, f"snapshot-{snap['fetched_at_utc'].replace(':', '')}.json")
    with open(path, "w") as f:
        json.dump(snap, f)
    return path

def load_snapshot(path):
    with open(path) as f:
        return json.load(f)
