import sys, json, hashlib
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
EV = Path(r"D:\heng-chain\evidence")
recs = {}
for u in ("U5", "U6"):
    p = EV / f"{u}.json"
    recs[u] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
statuses = {u: (r["status"] if r else "MISSING-RECORD") for u, r in recs.items()}
h = hashlib.sha256()
for u in ("U5", "U6"):
    if recs.get(u):
        h.update((recs[u].get("core_fp") or recs[u]["record_sha256"]).encode())
all_ok = all(s == "VERIFIED" for s in statuses.values())
any_dm = any(s == "DATA-MISSING" for s in statuses.values())
report = {
    "chain": "VEA raw scores (217 CSV) -> independent reconcile -> Zenodo 24942211",
    "unit_statuses": statuses,
    "chain_fingerprint": h.hexdigest(),
    "verdict": ("VERIFIED" if all_ok else
                ("DATA-MISSING (honest, not a pass)" if any_dm else "REFUTED")),
    "edges_machine_checked": {
        "raw->reconcile": "scores zip sha256 pinned as unit input",
        "reconcile->published": "published record checksum == registered value",
        "fresh-run": "resume state deleted before U5 (no cached pass)",
    },
}
(EV / "chain2.receipt.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print("verdict:", report["verdict"])
print("chain2 fingerprint:", report["chain_fingerprint"][:32])
sys.exit(0 if all_ok else (4 if any_dm else 2))
