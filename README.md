# heng-language · 「衡」语言研究

> 活的语言报告 + 研究笔记。**不是实现**——受限核心的参考实现见
> [`heng-seed`](https://github.com/YIMENGLAOSHI/heng-seed)；设计权威文本见
> [`evidence-schema/docs/45`](https://github.com/YIMENGLAOSHI/evidence-schema)（逐字收录，含评审注记）。
> 本仓回答三个问题：**这是什么语言、它的语义是什么、它凭什么成立。**

## 一句话定性

> **「衡」是信息流类型系统（information-flow typing），格不是"机密级"而是"证据级"，
> 要防的泄漏不是秘密下泄，而是信任上洗（trust laundering）。**
> 类型错误 = 未证冒充已证、数值冒充形式、事后冒充预注册、缺席冒充通过。

它不是"再造一个 Lean/Agda"（那是设计文档明确排除的路线 B），而是路线 C：
**证据驱动的小型语言 + 多后端**。原语不是"计算"，是**有保证的断言**（warranted assertion）。

## 仓库地图

| 文件 | 内容 |
|---|---|
| `docs/01-what-it-is.md` | 定性分析：为什么"账号即语言"是字面为真 |
| `docs/02-formal-semantics.md` | 判定形式、证据格代数、四值操作语义、链指纹、单调性定理 |
| `docs/03-grammar.md` | research-unit/v1 语法（EBNF）+ 断言 DSL + 退出码约定 |
| `docs/04-case-study-chain.md` | **已验证案例 ×2**：registry→figpipe→Zenodo（`3da613d2…`）+ VEA 深算→发布记录（`e8a28494…`）；含 Agda 双内核复核与缺席诚实性实验 |
| `docs/05-lineage.md` | 谱系对照：Why3 / LIO / Nix / CEGIS / PROV / 预注册——哪些是重组，哪些无先例 |
| `docs/06-open-problems.md` | 开放问题与停止条款（薄壳陷阱、相关性失效、吞吐瓶颈） |
| `examples/` | 可运行：单元运行器 + 4 单元链定义（`python heng_chain.py run units/*.json`） |

## 快速验证本仓自己的主张

```bash
cd examples
python heng_chain.py run units/U1.json units/U2.json units/U3.json units/U4.json
# 期望：CHAIN SUMMARY 全 VERIFIED，链指纹折叠三级 record_sha256
```

## 三重边界（自我约束）

1. 不替代 Lean / Agda / mathlib；不承诺自动生成真理。
2. AI 只生成候选，不签署语义、物理意义或最终评审结论。
3. 本仓若开始长出"第二套实现"，即违反 R2 语法冻结条款——实现唯一归 heng-seed。

## 许可证

文档 CC-BY-4.0；`examples/` 代码另按 MIT。R4 常量逐字携带：
*"flag is a triage request, not a verdict of misconduct."*
