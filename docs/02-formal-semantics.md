# 02 · 形式语义（草构，v0.1）

> 目标：把 docs/45 的自然语言规格提升为可推理的数学对象。
> 状态：草案——判定规则与格公理已定，元定理的证明留白处已标注。

## 1. 证据格 E

两维积格 E = M × S：

- **方法格 M**（序化即五级阶梯）：
  `generated ⊑ executed ⊑ machine_checked ⊑ numerically_reproduced ⊑ formally_proved ⊑ formally_proved(dual)`
  独立分支：`literature_delegated`、`assumed(postulate)` 与 `open_conjecture` 不可经
  任何规则升级为已证（升级规则缺失即禁止）。
- **来源格 S**：
  `self_generated ⊑ independent_code_review ⊑ third_party_replication ⊑ public_first_party_data`
  与 `unverifiable_source`（吸收元下界）。

**天花板函数**：单元的可达等级 `ceiling(u) = meet( 所有必要输入的 (m,s) )`，
meet 按格序逐维取交。这就是 §4.3 单调律的形式化：

> **(单调性 / 非干涉)** 对任何派生单元 d 与其必要输入集 I：
> `status(d) ⪯ ⨅_{i∈I} coordinate(i)`。
> 违反单调性的单元不是"弱证明"，是**类型错误**。
>
> 证明义务：对 eval 规则逐条归纳。【留白：attack 部分覆盖时的坐标降格规则待定】

映射说明：`externally_validated =（方法 ≥ numerically_reproduced ∧ 来源 ≥ third_party_replication）`。

## 2. 判定形式

```
Γ ⊢_κ  u : (m, s) ⟼ R        读作：内核集 κ 下，单元 u 以证据坐标 (m,s) 成立，产出记录 R
```

Γ 是单元上下文（含每个引用的 record_sha256）。记录 R 的自指纹：

```
record_sha256(R) = sha256( canon(R − {record_sha256}) )        canon = 键序规范化 JSON
```

链指纹（拓扑序折叠）：`fp(u_n) = sha256( fp(u_1) ‖ … ‖ fp(u_n) )`，
每个下游记录内嵌 `upstream_record_sha256` —— 验证末端 = 验证全链。

## 3. 四值操作语义（自然规则）

状态集 V = { VERIFIED, REFUTED, UNKNOWN, DATA-MISSING }。核心规则：

```
(Run)     cmd ⇓ code=0 ∧ 所有 assert 通过                 ⇒ VERIFIED
(Refute)  cmd ⇓ code=0 ∧ ∃assert 失败  (打印实测值)        ⇒ REFUTED
(Absent)  输入文件缺失 ∨ 外部服务不可达 ∨ exit ∈ {3,4}      ⇒ DATA-MISSING
(Blocked) ∃dep ∈ depends_on, status(dep) ≠ VERIFIED        ⇒ UNKNOWN（不运行）
```

**语义约束（不可违反）**：
1. `DATA-MISSING ⇏ pass`，`UNKNOWN ⇏ pass`（四值不塌缩为二值）；
2. (Blocked) 优先于运行——依赖未定时下游连求值都不发生（fail-closed）；
3. 断言失败必须打印**实测值**，禁止模板文案（"通过的文本在说谎"家规的形式化）。

## 4. 双内核等价

```
Equiv(u) ⇔ normalize(π_tactic(u)) = normalize(π_term(u))        （风格维）
        ∧ fingerprint(⟦u⟧_Lean) = fingerprint(⟦u⟧_Agda)          （内核维）
        ∧ echo(axiom_footprint(Lean) ∩ axiom_footprint(Agda))    （公理维, R2）
```

- 风格不等 → 单元不通过（禁止"看起来相同"）；
- 内核不等 → **语义冲突单**（TYPE-MISMATCH 硬 / NORMALIZATION-OUTSIDE-SUBSET 软，分级防淹没）；
- 任一内核缺席 → `dual_kernel` 坐标**不可达**，上限自动降为 single-kernel（缺席即声明）。

【开放：跨内核"同一命题"的判定在多大片段上可决定？univalence 类命题
（Lean 公理化 vs cubical Agda 定理化）预期落在不可判定带——见 06。】

## 5. 时间语义

`prediction` 块的合法迁移（状态机，普通编辑不可绕过）：

```
DRAFT ──登记(timestamp, version_hash)──▶ LOCKED
LOCKED ──数据到达──▶ SURVIVED | FALSIFIED(on_falsified: NARROW|ARCHIVE|REBORN)
LOCKED ──修改命题/阈值──▶ POST-HOC（降级；旧版永久保留；修正版=新登记）
```

`version_hash` 必须锚定到外部不可回退介质（git commit / Zenodo DOI 双写）。

## 6. 与相邻形式体系的关系（精确化）

| 体系 | 共享 | 「衡」的增量 |
|---|---|---|
| 信息流类型（Fable/LIO） | 格上单调律、非干涉 | 格对象 = 认识论状态而非机密级 |
| Curry-Howard | 命题即类型（经后端） | 增加"证据坐标"作为第二重标注，与证明项正交 |
| 故障树/BFT | 双内核冗余、共因分析 | 冗余对象是**验证器**而非执行器 |
| 可复现构建（Nix） | 哈希锚定、依赖 DAG | 锚定对象是**结论**而非产物 |

## 7. 未完成的语义（诚实清单）

- 合取/析取/量词化单元的证据坐标合成规则（格 meet 只覆盖了"依赖"，未覆盖"逻辑组合"）；
- attack 覆盖率 → 方法坐标的量化函数（部分覆盖降几级？）；
- 相关性失效：两个共享 bug 的"独立"数值验证——单调律按输入格取 meet，
  但输入格无法表达共因（需要依赖图上的等价类收缩，未定义）；
- 元定理（可靠性：`Γ ⊢ u : (m,s) ⟹ u 在 (m,s) 语义下成立`）的陈述依赖
  后端可靠性假设，目前只能条件化证明。
