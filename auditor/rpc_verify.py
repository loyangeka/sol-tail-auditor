"""Lightweight Solana mainnet JSON-RPC existence check (getAccountInfo).
Safe fallback: any failure -> RPC_UNVERIFIED, never raises. Offline mode
replays the status stored in the snapshot, so results stay deterministic."""
import json, os, urllib.request

RPC = os.environ.get("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")

def verify_pool(address):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "getAccountInfo",
                       "params": [address, {"encoding": "base64"}]}).encode()
    req = urllib.request.Request(RPC, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            result = json.loads(r.read().decode()).get("result") or {}
        return "RPC_VERIFIED" if result.get("value") else "RPC_NOT_FOUND"
    except Exception:
        return "RPC_UNVERIFIED"
