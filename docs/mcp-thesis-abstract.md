# 摘要

本文以 FinFE 中文金融评论为对象，比较传统分类器、预训练编码器与三种大语言模型。原评估文件约 54% 的记录与训练文件重叠。去重并处理冲突后，在固定划分上，三种 LoRA 模型的三种子平均宏 F1 为 0.798～0.807，RoBERTa 为 0.778。训练重复的事后比较显著，但种子 42 的配对检验经多重校正后未证实对 RoBERTa 的优势。Qwen3 零样本准确率为 67.1%，平均置信度为 96.4%。高精度重推后，测试集内交叉拟合使其负对数似然从 2.857 降至 0.796。七档对照中，Qwen3 相对 BERT 的宏 F1 优势从 0.3757 缩至 0.0434，未识别出唯一临界点。

**关键词：** 金融情感分析；LoRA；配对检验；置信度校准

# Abstract

This study compares traditional classifiers, pretrained encoders and three large language models on Chinese financial comments from FinFE. About 54% of the original evaluation records overlapped with the training file after text normalization. After removing duplicates and handling conflicting labels, the three LoRA models averaged 0.798–0.807 macro-F1 across three seeds on a fixed split, compared with 0.778 for RoBERTa. Post hoc comparisons across training runs were significant, but paired tests on seed 42 did not establish an advantage over RoBERTa after correction for multiple comparisons. Zero-shot Qwen3 achieved 67.1% accuracy with 96.4% mean confidence. Using probabilities saved at higher precision in a new inference run, cross-fitted temperature scaling reduced negative log likelihood from 2.857 to 0.796. Across seven training sizes, the Qwen3 LoRA advantage over BERT narrowed from 0.3757 to 0.0434 macro-F1, with no identifiable unique crossover. These calibration estimates and single-run ablations are internal assessments and do not establish performance on other sources.

**Keywords:** financial sentiment; LoRA; paired tests; calibration
