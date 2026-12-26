# 03 · 语法：research-unit/v1

> 原则（docs/45 §10-R2 语法冻结）：新增构造必须先在真实试点中证明必要。
> 本文冻结的是**单元外壳**（unit envelope）；内部证明体语法由后端（Lean/Agda）负责。

## 1. EBNF（JSON 表面形）

```ebnf
unit        = { "unit": id, "statement": text, "depends_on": [id],
                "verify": verify, "evidence": evidence,
                "conflicts": [conflict]? }          (* v1.1 *)
conflict    = { "kind": "hard" | "soft", "why": text }
verify      = { "command": [argv], "expect_exit": int | [int],
                "inputs": [input], "outputs": [path], "assert": [assert],
                "timeout": int? }
input       = { "file": path, "sha256": hex? } | { "url": uri, "md5": hex?, "size": int? }
assert      = assertEq | assertSum | assertContains | assertUpstream | assertMd5
assertEq    = { "file": path, "json_at": jpath, "equals": json }
assertSum   = { "file": path, "json_at": jpath, "sum_equals": number }
assertContains = { "file": path, "json_at": jpath, "contains": text }
assertUpstream= { "upstream_is_input": true, "upstream": id,
                  "output": path, "is_input": path }     (* 跨单元哈希边 *)
assertMd5   = { "md5_file": path, "equals": hex }
jpath       = ( key | index ) ( "|" ( key | index ) )*    (* 空串 = 整文档 *)
evidence    = { "method": mcoord, "source": scoord, "ceiling": mcoord }
```

## 2. 语义约定（运行器必须实现）

| 约定 | 规则 |
|---|---|
| 四值状态 | VERIFIED / REFUTED / UNKNOWN / DATA-MISSING，禁止塌缩 |
| 退出码 | 0=正常；3,4=DATA-MISSING（外部不可达/缺数据）；其余非期望码=REFUTED |
| 依赖门 | 任一依赖非 VERIFIED → 本单元 UNKNOWN，**不运行** |
| 输入锚 | 声明 sha256 的输入先验哈希，不符 → REFUTED（不执行命令） |
| 断言报告 | 每条断言必须打印**实测值**；空集/缺失字段不得静默通过 |
| 记录指纹 | **v1.1 拆分**：`core_fp` = 确定性核（unit/statement/status/inputs/outputs/asserts/upstream_core_fp/conflicts/evidence）的 sha256；`record_sha256` = 全记录（含 timestamp/environment）。链折叠一律用 core_fp |
| 链折叠 | 链指纹 = 拓扑序 core_fp 串联再哈希；跨环境逐字复现（实测两次 `d71562ec…` 一致） |
| 冲突单分级 | `conflicts[].kind == "hard"` → 一票否决 REFUTED；`"soft"` → VERIFIED-with-debt，逐条追加 `debt.jsonl`（含 core_fp 绑定）。分级实现首版曾现"记录降级、返回旧值"缺陷，已由 T2 回归用例锁死（run_unit 返回值一律以落盘记录为准） |

## 3. 断言 DSL 的设计取舍

- **声明式，非图灵完备**：断言只能读 JSON 产物做等值/求和/包含/哈希比较。
  理由：断言本身是证据的一部分，必须可被第三方无代码执行地复核。
  需要程序化校验时，把它放进 `command`（外部函数），让运行器记录其退出码——
  **可信边界在退出码，不在脚本内容**。
- `jpath` 用 `|` 分隔（非 `.`）：真实数据键含点（`"v7.94"`、`"honest 3.91%"`），
  这是链案例研究（04）里第一条 FAIL 教出来的。
- `upstream_is_input` 是一等构造：跨单元数据边不靠"约定同一路径"，
  靠哈希相等强制——统一格式的核心机制。

## 4. 与 docs/45 高层构造的映射

docs/45 §5 的 `meaning / theorem / postulate / conjecture / prediction / translate`
是**阶段二表面语法**；本 v1 是它们的**外壳承载格式**：

| docs/45 构造 | v1 外壳承载 |
|---|---|
| meaning 块 | `statement` + （阶段二）`meaning` 字段，未锚定 → draft |
| 双风格 theorem | `command` 调 heng-seed 规范化器，`assert` 比对指纹 |
| postulate | 上游单元 status=UNKNOWN + 坐标 `assumed`，单调律自动压天花板 |
| attack/shrink | `command` 调数值引擎；exit 3 区分 DATA-MISSING |
| prediction | `evidence` + 外部锚（git/Zenodo 双写 version_hash），状态机在记录层 |
| translate | 两个单元 + 一条 `upstream_is_input` 型哈希边 + preserves/does_not_carry 清单 |

## 5. 版本策略

`research-unit/v1` 冻结条件：≥3 个异构仓的单元互验通过（当前：TOE-SYLVA、
figpipe、Zenodo 记录 = 1 条链已达成；待 VEA、score-ir 接入后升 v1.0 冻结）。
