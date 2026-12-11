#!/usr/bin/env python3
"""1-click reproducibility verifier: reruns offline audit, checks SHA-256 manifest."""
import hashlib, json, subprocess, sys, pathlib
root = pathlib.Path(__file__).parent
manifest = json.loads((root/"MANIFEST.json").read_text())
ok = True
for rel, want in manifest["files"].items():
    got = hashlib.sha256((root/rel).read_bytes()).hexdigest()
    print(("OK  " if got==want else "FAIL"), rel)
    ok &= got==want
out = subprocess.run([sys.executable,"run_auditor.py","--offline",
  "snapshots/snapshot-2026-12-11T094315Z.json"],capture_output=True,text=True,cwd=root)
sha = [l.split()[-1] for l in out.stdout.splitlines() if "report_sha256" in l]
print("report_sha256:", sha[0] if sha else "MISSING")
ok &= bool(sha) and sha[0]==manifest["report_sha256"]
print("VERIFIED" if ok else "MISMATCH"); sys.exit(0 if ok else 1)
