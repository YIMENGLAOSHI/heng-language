# 04 · 案例研究：一条已验证的跨域链（2026-12-26）

> 本文件每个数字都来自实际运行记录（`examples/evidence/`），非演示性虚构。

## 1. 链路

```
U1  TOE-SYLVA 仓（GitHub, 本地克隆）
     axiom_registry.json + P0 报告 + proof_rate.json + dashboard
     │  4 输入 sha256 锚定 → 提取 → 6 断言（448=250/142/42/14, 198, 196, 253, 3.91%）
     ▼
U2  figpipe（独立出图工具，D:\figpipe）
     │  upstream_is_input 哈希边：U2 输入 == U1 输出（sha256 相等，机器强制）
     │  确定性重建 4+1 图 → 9 断言读 receipt 实测值回对 U1
     ▼
U3  Zenodo 发布记录 25646318
     │  活取 API（非缓存）→ 本地 bundle md5 d1702d7c… == 记录 checksum
     │  == filesize 110675277 == DOI 字段，4 断言
     ▼
U4  链合报
     三条 record_sha256 拓扑折叠 → 链指纹
```

## 2. 结果

| 单元 | 状态 | 断言 | 记录指纹（前 16） |
|---|---|---|---|
| U1 | VERIFIED | 6/6 | `53d681cf9fa34167` |
| U2 | VERIFIED | 9/9（含跨单元边） | `ecd71aae6f77ddc8` |
| U3 | VERIFIED | 4/4 | （见 examples/evidence/U3.json） |
| U4 | VERIFIED | verdict=VERIFIED | 链指纹 `3da613d28fc227533f635507351d48c8fa142051a17c70a3b03a0dc2a5a88859` |

### v1.1 重折（env-free core_fp，2026-12-26）

链1 = `d71562ec476d532e4df5a3dbe8ac72db`（两次独立折叠逐字一致——确定性验收通过）；
链2 = `a7ceae3777b358e4a7fbf1576360ebc4`。

### 冲突单分级回归用例（examples/units/T1·T2.json）

- **T1 soft**：断言全过 + 声明 NORMALIZATION-OUTSIDE-SUBSET →
  `VERIFIED-with-debt`，debt.jsonl 落账并绑定 core_fp；
- **T2 hard**：断言全过 + 声明 TYPE-MISMATCH → `REFUTED`（一票否决）；
- **实现期现场抓获**：分级首版 `run_unit` 返回旧状态（记录 REFUTED、返回
  VERIFIED）——"通过的文本在说谎"在元层复演，被 T2 当场打回并固化为回归
  用例（返回值一律以落盘记录为准）。

## 3. 这个案例证明了什么

1. **包壳可行**：三个异构系统（git 仓 / Python 工具 / 发布平台）零重写接入，
   统一格式 = 4 个 unit JSON + 1 个 ~160 行运行器。
2. **跨单元边是机器强制的**：U1→U2 的 `upstream_is_input` 断言失败过
   （第一版引用了错误的 receipt 形状，KeyError）——链**拒绝**而不是带病通过，
   修正形状后全绿。fail-closed 在真实错误上验证了自身。
3. **外部世界的不确定性被语义吸收**：同日 Zenodo 经历 504（全站故障）→
   恢复；U3 设计为活取 + 3 次重试 + exit 3 → DATA-MISSING，
   故障期间链会显示 DATA-MISSING 而**不是**假绿。本次运行赶上恢复窗口，VERIFIED。
4. **发布物可被链反向核验**：已发布 DOI 的内容完整性（md5/size）成为链上断言，
   "发布即冻结"从流程约定变成可复跑检查。

## 4. 复跑

```bash
cd examples
python heng_chain.py run units/U1.json units/U2.json units/U3.json units/U4.json
```

注意：U1/U2 需要 TOE-SYLVA 克隆与 figpipe 在声明路径存在，否则如实 DATA-MISSING；
U3 需要 Zenodo 可达。链指纹在环境等价时逐字复现（record 含 timestamp 字段，
跨环境比对应折叠 status/asserts/outputs——v1.1 计划拆出 env-free 指纹核）。

## 4b. 第二条链：VEA 深算 → 发布记录（同日，VERIFIED）

```
U5  vea_reconcile_all 新鲜重跑（先删 resume state —— 非缓存通过）
     输入锚：zero_shot_scores.zip sha256 3fd7cdb5… + 官方 Spearman 表
     断言 5/5：assays_done=217, pairs=13888, max|Δ|=0.0005<1e-3,
              frac_lt_1e-3=1.0, worst_gt_5e-3 长度=0
     ▼
U6  Zenodo 已发布 VEA 记录 24942211 活取对账
     断言 3/3：artifacts checksum e113672c… == 登记值, size 358750, DOI
```

verdict=**VERIFIED**，链2指纹 `e8a28494fdd6e3a72c1d2188fe7a57ed`
（`examples/evidence/chain2.receipt.json` 原件在仓）。

## 4c. Agda 双内核的现场核验与诚实性实验（2026-12-26）

- `heng` 仓（实现）已含 **Cauchy 试点单元** `cauchy_const / cauchy_suc`，
  提交证据记录 agda rc=0、`Agda version 2.9.0`——本机干净克隆重跑 selftest **11/11 PASS**。
- **诚实性实验**：将 `D:\tools\agda\agda.exe` 改名隐藏后重跑 `add_zero`，
  状态自动降为 `VERIFIED_FORMAL_LOCAL`，证据字段如实写
  `agda: {rc: None, status: NOT_VERIFIED, version: absent}`；恢复后回到
  `VERIFIED_DUAL_KERNEL`。**缺席即声明是活语义，不是文档承诺。**
- 过程教训（如实记）：本轮曾误判"本机无 Agda"并绕行 winget/scoop 安装，
  实际 `D:\tools\agda\agda.exe`（Agda 2.9.0）自 12-22 已存在——
  工具链探测应先查代码内的候选路径，再查包管理器。

## 5. 已知不完美（不藏）

- record 含 timestamp → 链指纹非纯确定性（见上，v1.1 修）；
- U3 校验的是"发布记录 == 本地包"，不是"Zenodo 存储字节 == 本地包"
  （后者需下载 105MB 全量比对，作为 U3b 挂起）；
- 断言 DSL 的 `json_at` 对缺失键抛异常而非 DATA-MISSING——运行器应捕获，
  列入 v1 修正清单（本案例的 KeyError 就是这条的现场证据）。
