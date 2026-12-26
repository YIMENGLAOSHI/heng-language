import sys, os, json, subprocess
sys.stdout.reconfigure(encoding='utf-8')
# Fresh full re-run of vea_reconcile_all (delete resume state first — no cached pass)
state = r"D:\Synthesis\vea\vea_reconcile_all_state.json"
res = r"D:\Synthesis\vea\vea_reconcile_all_results.json"
for p in (state, res):
    if os.path.exists(p):
        os.remove(p)
        print("cleared:", p)
env = {**os.environ, "VEA_DATA": r"D:\_vea_data", "PYTHONUTF8": "1"}
r = subprocess.run([sys.executable, "vea_reconcile_all.py"],
                   cwd=r"D:\_audit_sylva-vea", env=env,
                   capture_output=True, text=True, timeout=1800)
tail = (r.stdout or "").splitlines()[-4:]
print("\n".join(tail))
sys.exit(r.returncode)
