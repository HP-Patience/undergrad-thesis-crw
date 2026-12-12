# 基于LoRA微调的大语言模型中文金融情感分类研究

> 应用统计学本科毕业论文项目

远程仓库：[HP-Patience/undergrad-thesis-crw](https://github.com/HP-Patience/undergrad-thesis-crw)（公开）。

2026-12-13 双人编码：307 条中一致 190 条，分歧 117 条。分别报告两套完整分类与卡方检验，保留分歧，不设作者裁决。见正文 4.9 节和 `outputs/analysis/extension/coding_results.json`。

2026-12-12 补充核验：三模型各 1713 条零样本类别均未改变；Qwen3 未截断 NLL 2.8567，折外 0.7963。详见 `outputs/analysis/extension/precision.json`。七档 42 组已完成，训练种子检验与测试行区间分别报告，未识别唯一临界点。
论文与实验快照见 [Releases](https://github.com/Celyn-number3/undergrad-thesis-crw/releases)；环境、模型、数据、Release 和备份说明见 [复现与资产说明](docs/reproducibility.md)。

## Agent 工作入口

开始任务前，请读 [Skills 使用指南中的项目操作约定](skills/README.md)。本项目采用 **skill/README 指导 + Agent 按需执行 + 复用现有脚本**，不为使用技能引入 Modex 后端、Electron、数据库或新工具框架。

`skills/` 是参考流程和资源；`runtime/` 是已复制的本地运行环境，不等于自动启用。已有统计代码和 Word 生成链路保留，缺失能力按实际任务处理，不照搬旧迁移计划。`runtime/` 约 8 GB，现已由 `.gitignore` 排除；本机运行环境、凭据和第三方 Agent 技能副本不随仓库推送，`.claude/` 只提交 `CLAUDE.md` 与 `ars-install.json`。

## 研究简介

本项目以中文金融社交媒体文本情感分类（消极 / 中性 / 积极）为任务，系统比较传统机器学习、中文 BERT 与大语言模型（Qwen3、Qwen2.5、GLM，零样本 / 少样本 / LoRA 微调及 QLoRA 消融）的表现，并从统计学角度回答：大模型的优势是否显著、在多大数据规模下成立、其预测置信度是否可靠。

## 研究问题

| 编号 | 研究问题 |
| --- | --- |
| RQ1 | 性能差异如何受训练随机性、测试行抽样和多重比较影响？ |
| RQ2 | 校准、选择性预测和保形集合各支持什么决策？ |
| RQ3 | 模型在哪里失效，样本效率与计算成本的结论可外推到哪里？ |

## 数据

- FinFE（BBT-CFLEB 基准）：中文金融社交媒体文本情感三分类，公开文件去重重划分后：训练 8802 / 验证 979 / 测试 1713
- 来源：[BBT-FinCUGE-Applications](https://github.com/supersymmetry-technologies/BBT-FinCUGE-Applications)

## 方法

- 模型：TF-IDF + 逻辑回归 / SVM、BERT、RoBERTa-wwm-ext；Qwen3-8B、Qwen2.5-7B、GLM-4-9B 的零/少样本及 LoRA 微调；Qwen3 QLoRA 消融
- 统计评估：3 个训练种子、单因素 ANOVA / Welch / Tukey、McNemar + Holm、50000 次配对 Bootstrap + 十对比较的 Bonferroni 区间；同系列 Qwen3-1.7B/4B/8B 仅完成单次 QLoRA 资源消融；学习曲线已按七档三种子补做，幂律拟合仅作描述性
- 可靠性：ECE、Brier、测试分布内温度交叉拟合、选择性预测、保形预测与单元素子集准确率；三套零样本另做 float32 概率重推、五折交叉拟合和截断敏感性分析

## 实验环境

- GPU：NVIDIA RTX 3090（24GB）
- 工具：Python、PyTorch、transformers、peft、scikit-learn、statsmodels
- 锁定版本：`requirements-lock.txt`、`environment.yml`；数据和模型校验值：`configs/assets-sha256.txt`

## 目录结构

```text
.
├── docs/
│   ├── mcp-thesis-topic-plan.md   # 选题完整方案
│   ├── mcp-thesis-proposal.md     # 开题报告（Markdown）
│   ├── thesis-proposal.docx       # 开题报告（Word）
│   ├── mcp-literature-review.md   # 文献综述（Markdown）
│   ├── literature-review.docx     # 文献综述（Word）
│   ├── mcp-foreign-translation.md # 外文翻译（Markdown）
│   ├── foreign-translation.docx   # 外文翻译（Word）
│   └── foreign-translation-original.pdf # 外文翻译原文
└── README.md
```

## 文档

- [选题完整方案](docs/mcp-thesis-topic-plan.md)
- [开题报告（Markdown）](docs/mcp-thesis-proposal.md)
- [开题报告（Word）](docs/thesis-proposal.docx)
- [文献综述（Markdown）](docs/mcp-literature-review.md)
- [文献综述（Word）](docs/literature-review.docx)
- [外文翻译（Markdown）](docs/mcp-foreign-translation.md)
- [外文翻译（Word）](docs/foreign-translation.docx)
- [外文翻译原文（PDF）](docs/foreign-translation-original.pdf)

> 下一台电脑继续研究：先读 [NEXT_TASKS.md](NEXT_TASKS.md)。

## 进度

- [x] 确定选题与研究方案
- [x] 开题报告（数据划分已更正为 8802 / 979 / 1713）
- [x] 文献综述
- [x] 外文翻译
- [x] 环境配置与数据探索
- [x] 实验 E1–E5（基线、零/少样本、LoRA 多种子、统计检验、校准与选择性预测、消融）
- [x] 补充分析：训练/验证曝光、共同未曝光文本比较、重复记录一致性和噪声情景推算、保形预测
- [x] 论文初稿：摘要、第 1–5 章、参考文献（`docs/thesis-draft.docx`，由 `scripts/build_draft.py` 合并生成）
- [x] 第一轮方法审查与修订：代码、正文、摘要、结论及 Word 同步；见 `docs/mcp-methodology-revision-round1.md`
- [x] 数字检索初筛（`scripts/check_numbers.py`）；仅检查数值能否找到，不替代逐表和论断核验
- [x] 高精度零样本概率重推、NLL、温度和敏感性复核
- [ ] 导师意见与修改
- [x] 学校模板、Word 原生公式、致谢与 PDF 导出
- [ ] 中期检查、终稿、答辩

> 论文 Word 生成：各章修改后运行 `python scripts/build_draft.py`，再用 `scripts/md2docx.py` 转 docx。

## 仅重算现有预测的分析入口

以下命令在项目根目录运行，会更新 `outputs/analysis/`，不训练模型或改写预测 CSV：

```bash
python -m src.analysis.stats
python -m src.analysis.conformal
python -m src.analysis.leakage
python -m src.analysis.label_noise
python -m src.analysis.probability_precision
```

历史开题和选题方案保留为过程记录；当前执行范围以正式任务书及 NEXT_TASKS.md 为准。

当前审阅件：`outputs/final/论文初稿_模板就地填充_基于LoRA微调的大语言模型中文金融情感分类研究.docx` 及同名 PDF。复现附录、致谢、错误编码规则、高精度重推、七档学习曲线和同系列 QLoRA 资源消融已加入。100、250、500、1000、2000、4000、8802 条已完成 BERT/Qwen3 两模型三种子对照；同系列 QLoRA 单次资源消融也已完成。尚非已签署终稿。
