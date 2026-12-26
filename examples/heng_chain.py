#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""heng_chain.py — 阶段一单元运行器（docs/45 §4 的包壳/FFI 形态）。

一个格式统一整条链：unit JSON → 输入哈希校验 → 外部命令（原样 FFI，不改工具）
→ 断言求值 → 证据记录（含上游记录指纹）→ 四值状态。
UNKNOWN / DATA-MISSING 永不渲染为成功。

用法:  python heng_chain.py run units/U1.json [units/U2.json ...]
       python heng_chain.py status
"""
import sys, os, json, hashlib, subprocess, platform, datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent
EV = ROOT / "evidence"
EV.mkdir(exist_ok=True)

def sha256_file(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, ensure_ascii=False, separators=(",", ":"))

def json_at(obj, dotted):
    cur = obj
    for k in (dotted.split("|") if dotted else []):
        cur = cur[int(k)] if isinstance(cur, list) else cur[k]
    return cur

def eval_assert(a, base):
    """ops: equals / sum_equals / keys / upstream_is_input / md5_file / contains"""
    if "md5_file" in a:
        p = base / a["md5_file"]
        m = hashlib.md5(p.read_bytes()).hexdigest()
        return (f"md5({a['md5_file']}) == {a['equals']}", m == a["equals"], m)
    if "upstream_is_input" in a:
        up = json.loads((EV / f"{a['upstream']}.json").read_text(encoding="utf-8"))
        oh = {o["file"]: o["sha256"] for o in up["outputs"]}
        local = base / a["is_input"]
        h = sha256_file(local)
        want = oh.get(a["output"])
        return (f"upstream {a['upstream']}:{a['output']} == local {a['is_input']}",
                want is not None and want == h, h[:16])
    f = base / a["file"]
    doc = json.loads(f.read_text(encoding="utf-8")) if f.suffix == ".json" else None
    v = json_at(doc, a["json_at"]) if doc is not None and "json_at" in a else None
    if "equals" in a:
        ok = v == a["equals"]
        return (f"{a['file']}:{a.get('json_at','')} == {a['equals']}", ok, v)
    if "lt" in a:
        ok = isinstance(v, (int, float)) and v < a["lt"]
        return (f"{a['file']}:{a.get('json_at','')} < {a['lt']}", ok, v)
    if "length_equals" in a:
        n = len(v) if isinstance(v, (list, dict, str)) else -1
        return (f"{a['file']}:{a.get('json_at','')} len == {a['length_equals']}", n == a["length_equals"], n)
    if "sum_equals" in a:
        s = sum(v.values()) if isinstance(v, dict) else sum(v)
        return (f"{a['file']}:{a.get('json_at','')} sum == {a['sum_equals']}",
                abs(s - a["sum_equals"]) < 1e-9, s)
    if "contains" in a:
        return (f"{a['file']} contains {a['contains']!r}", a["contains"] in (v or ""), v if isinstance(v, str) else type(v).__name__)
    return ("unknown assert op", False, a)

def run_unit(path):
    u = json.loads(Path(path).read_text(encoding="utf-8"))
    uid, base = u["unit"], ROOT
    print(f"\n===== {uid}: {u['statement'][:70]} =====")

    # 依赖必须 VERIFIED，否则本单元 UNKNOWN（不运行，不沉默通过）
    for dep in u.get("depends_on", []):
        rec = EV / f"{dep}.json"
        if not rec.exists() or json.loads(rec.read_text(encoding="utf-8"))["status"] != "VERIFIED":
            print(f"  BLOCKED: dependency {dep} not VERIFIED")
            write_record(uid, u, "UNKNOWN", [], [], None, [], dep, None)
            return "UNKNOWN"

    # 输入哈希
    inputs = []
    for i in u.get("verify", {}).get("inputs", []):
        p = base / i["file"]
        if not p.exists():
            print(f"  DATA-MISSING input: {i['file']}")
            write_record(uid, u, "DATA-MISSING", [], [], None, [], i["file"], None)
            return "DATA-MISSING"
        h = sha256_file(p)
        ok = (h == i["sha256"]) if "sha256" in i else True
        inputs.append({"file": i["file"], "sha256": h})
        if not ok:
            print(f"  REFUTED input hash: {i['file']}")
            write_record(uid, u, "REFUTED", inputs, [], None,
                         [(f"input hash {i['file']}", False, h[:16])], None, None)
            return "REFUTED"
        print(f"  input ok: {i['file']} {h[:16]}")

    # 外部命令（FFI：原样执行，不包装不改写）
    cmd = u["verify"]["command"]
    r = subprocess.run(cmd, cwd=str(base), capture_output=True, text=True, timeout=u["verify"].get("timeout", 900))
    code = r.returncode
    print(f"  exit={code}")
    if code in (3, 4):
        write_record(uid, u, "DATA-MISSING", inputs, [], code, [], "external:DATA-MISSING", None)
        print("  status: DATA-MISSING (external, not a pass)")
        return "DATA-MISSING"
    exp = u["verify"].get("expect_exit", 0)
    exp = exp if isinstance(exp, list) else [exp]
    if code not in exp:
        print("  stderr tail:", (r.stderr or "")[-300:])
        write_record(uid, u, "REFUTED", inputs, [], code,
                     [(f"exit_code == {u['verify'].get('expect_exit',0)}", False, code)], None, None)
        return "REFUTED"

    # 输出哈希
    outputs = [{"file": o, "sha256": sha256_file(base / o)} for o in u["verify"].get("outputs", [])]
    for o in outputs:
        print(f"  output: {o['file']} {o['sha256'][:16]}")

    # 断言
    results = []
    all_ok = True
    for a in u["verify"].get("assert", []):
        msg, ok, measured = eval_assert(a, base)
        results.append({"check": msg, "pass": bool(ok), "measured": str(measured)})
        print(f"  [{'PASS' if ok else 'FAIL'}] {msg}  -> {measured}")
        all_ok &= bool(ok)

    status = "VERIFIED" if all_ok else "REFUTED"
    rec = write_record(uid, u, status, inputs, outputs, code, results, None, None)
    status = rec["status"]  # 以落盘记录为准：hard 冲突在写盘时降级，返回值必须同步
    print(f"  status: {status}")
    return status

def write_record(uid, u, status, inputs, outputs, code, asserts, blocked_by, env_note):
    up = {}
    for dep in u.get("depends_on", []):
        rec = EV / f"{dep}.json"
        if rec.exists():
            prev = json.loads(rec.read_text(encoding="utf-8"))
            up[dep] = prev.get("core_fp") or prev["record_sha256"]
    # v1.1 冲突单分级：hard 冲突一票否决；soft 冲突通过但入债务账本
    conflicts = u.get("conflicts", [])
    hard = [c for c in conflicts if c.get("kind") == "hard"]
    soft = [c for c in conflicts if c.get("kind") == "soft"]
    if hard and status == "VERIFIED":
        status = "REFUTED"
    rec = {
        "unit": uid, "statement": u["statement"], "status": status,
        "inputs": inputs, "outputs": outputs, "exit_code": code,
        "asserts": asserts, "blocked_by": blocked_by,
        "depends_on": u.get("depends_on", []), "upstream_core_fp": up,
        "conflicts": conflicts,
        "evidence": u.get("evidence", {}),
    }
    # env-free 确定性核指纹：不含 timestamp/environment/record_sha256
    rec["core_fp"] = hashlib.sha256(canon(rec).encode("utf-8")).hexdigest()
    rec["schema_version"] = "heng-evidence/v1.1"
    rec["timestamp"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    rec["environment"] = {"python": platform.python_version(), "platform": platform.platform()}
    body = canon({k: v for k, v in rec.items() if k != "record_sha256"})
    rec["record_sha256"] = hashlib.sha256(body.encode("utf-8")).hexdigest()
    (EV / f"{uid}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    if soft and status == "VERIFIED":
        with open(ROOT / "debt.jsonl", "a", encoding="utf-8") as d:
            for c in soft:
                d.write(json.dumps({"unit": uid, "kind": "soft", "why": c.get("why", ""),
                                    "core_fp": rec["core_fp"]}, ensure_ascii=False) + "\n")
        print(f"  NOTE: {len(soft)} soft conflict(s) → debt.jsonl (VERIFIED-with-debt)")
    return rec

def main():
    args = sys.argv[1:]
    if args and args[0] == "run":
        statuses = {}
        for p in args[1:]:
            statuses[Path(p).name] = run_unit(p)
        print("\n===== CHAIN SUMMARY =====")
        for k, v in statuses.items():
            print(f"  {k}: {v}")
        n_bad = sum(1 for v in statuses.values() if v != "VERIFIED")
        return 0 if n_bad == 0 else (4 if all(v in ("VERIFIED", "DATA-MISSING") for v in statuses.values()) else 2)
    print(__doc__)
    return 0

if __name__ == "__main__":
    sys.exit(main())
