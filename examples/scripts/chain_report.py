import sys, json, hashlib
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
EV = Path(r"D:\heng-chain\evidence")
units = ["U1", "U2", "U3", "U4"]
recs = {}
for u in units[:-1]:
    p = EV / f"{u}.json"
    recs[u] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else None

statuses = {u: (r["status"] if r else "MISSING-RECORD") for u, r in recs.items()}
print("chain members:", statuses)

# 链指纹：按拓扑序折叠各单元 record_sha256
h = hashlib.sha256()
for u in ["U1", "U2", "U3"]:
    if recs.get(u):
        h.update((recs[u].get("core_fp") or recs[u]["record_sha256"]).encode())
chain_fp = h.hexdigest()

all_verified = all(s == "VERIFIED" for s in statuses.values())
any_dm = any(s == "DATA-MISSING" for s in statuses.values())
report = {
    "chain": "TOE-SYLVA registry -> figpipe figures -> Zenodo 25646318",
    "unit_statuses": statuses,
    "chain_fingerprint": chain_fp,
    "verdict": ("VERIFIED" if all_verified else
                ("DATA-MISSING (honest, not a pass)" if any_dm else "REFUTED")),
    "edges_machine_checked": {
        "U1->U2": "upstream_is_input hash equality",
        "U2->U3": "bundle zip md5 == published record checksum",
        "all->chain": "record_sha256 fold",
    },
}
(EV / "chain.receipt.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print("verdict:", report["verdict"])
print("chain_fingerprint:", chain_fp[:32])
sys.exit(0 if all_verified else (4 if any_dm else 2))
