<p align="center">
  <img src="assets/readme/hero.svg" width="100%" alt="undergrad-thesis-crw：本科毕业论文">
</p>

<p align="center">
  <strong>应用统计学本科毕业论文：用 LoRA 微调大语言模型，做中文金融文本的情感分类。</strong><br>
  从数据构建、训练配置到评估结果都留在仓里，配了锁定的依赖环境以便复现。
</p>

<p align="center">
  <a href="#提交"><img src="https://img.shields.io/badge/commits-35-3ec6b0?style=flat-square" alt="提交数：35"></a>
  <a href="#方法"><img src="https://img.shields.io/badge/method-LoRA-ff7a59?style=flat-square" alt="微调方法"></a>
  <a href="#可见性"><img src="https://img.shields.io/badge/visibility-private-8b93a1?style=flat-square" alt="私有仓库"></a>
  <a href="https://github.com/HP-Patience/undergrad-thesis-crw"><img src="https://img.shields.io/badge/topic-finance-nlp-8b93a1?style=flat-square" alt="课题"></a>
</p>

## 这是什么

本科毕业论文项目。研究问题是：在中文金融文本上，参数高效微调（LoRA）能否用较小的算力代价取得接近全参数微调的情感分类效果。

## 流程

1. **数据**：金融新闻与研报文本，人工标注情感极性
2. **训练**：基座模型 + LoRA 适配器，控制可训练参数比例
3. **评估**：准确率、F1，与全参微调、零样本基线对比
4. **输出**：实验表格与论文图表

## 目录

| 目录 | 内容 |
|---|---|
| `configs/` | 训练与评估配置 |
| `docs/` | 论文相关文档与实验记录 |
| `outputs/` | 模型产物与评估结果 |
| `environment.yml` | Conda 环境定义 |
| `requirements*.txt` | 运行时与锁定依赖 |

## 复现

```bash
conda env create -f environment.yml
conda activate thesis
python -m src.train --config configs/lora.yaml
```

## 说明

数据受版权与隐私限制，未包含在仓内；`docs/` 里有字段说明与获取方式。
