import sys, os, json, re, collections
sys.stdout.reconfigure(encoding='utf-8')
R = r"C:\Users\qiaoh\WorkBuddy\Claw\repos\_tmp_toe"
OUT = r"D:\heng-chain\state"
os.makedirs(OUT, exist_ok=True)

reg = json.loads(open(os.path.join(R, r"framework\axiom_registry.json"), encoding="utf-8").read())
ax = reg["axioms"]
by_cat = collections.Counter(a["category"] for a in ax)
methods = collections.Counter(a.get("reduction_method") for a in ax if a.get("reducible"))
json.dump({"by_category": dict(by_cat), "reducible_by_method": dict(methods)},
          open(os.path.join(OUT, "registry.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

txt = open(os.path.join(R, r"framework\p0_reconciliation_report.md"), encoding="utf-8",
           errors="replace").read()
five = {}
for m in re.finditer(r"\|\s*sweep(\d)[^|]*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|", txt):
    five[int(m.group(1))] = [int(m.group(i)) for i in range(2, 9)]
names = ["(1) vacuous", "(2) P-to-P", "(3) data-def", "(4) redefinition", "(5) substantive", "(6) bundling"]
cols = {names[i]: sum(five[k][i + 1] for k in five) for i in range(6)}
json.dump(cols, open(os.path.join(OUT, "fiveclass.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

evo = {}
for m in re.finditer(r"\|\s*(v7\.\d+|工作区[^|]*)[^|]*\|\s*\**(\d{3})\**\s*\|", txt):
    k = m.group(1).strip()
    evo["worktree" if not k.startswith("v7.") else k] = int(m.group(2))
json.dump(evo, open(os.path.join(OUT, "evolution.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

pr = json.loads(open(os.path.join(R, r"framework\proof_rate.json"), encoding="utf-8").read())
cats = pr["categories"]
dtxt = open(os.path.join(R, r"framework\proof_rate_dashboard.md"), encoding="utf-8",
            errors="replace").read()
rate = re.search(r"真实证明率\**\s*\|\s*\**([\d.]+)%", dtxt)
if not rate:
    print("DATA-MISSING: honest rate not found in dashboard")
    sys.exit(3)
rates = {"honest 3.91%": float(rate.group(1)),
         "dashboard (STALE)": cats["handcrafted"]["true_proof_rate_pct"],
         "batch tier": cats["batch"]["true_proof_rate_pct"],
         "other": cats["other"]["true_proof_rate_pct"]}
json.dump(rates, open(os.path.join(OUT, "proofrates.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("extracted 4 data files ->", OUT)
