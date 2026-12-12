# 致谢

感谢钱乐旦老师对本课题的指导，感谢温州大学数理学院的老师们在应用统计学课程中的教导。感谢 FinFE 数据集的整理者和开源模型、统计软件的维护者，使本文能够在同一批评论上比较不同方法并复核逐条预测。

# 附录1 复现资产清单

主实验代码快照为 51063b2f718a19e688f0f80c244a5f35e77c2725，补充训练入口版本为 275df0f91aa49840ec5062f1d6761ba22c2332d8。依赖见 requirements-lock.txt 和 environment.yml。文稿处理依赖另见 requirements-runtime-lock.txt。

FinFE 上游版本 03dc5aab。测试文件 SHA-256 为 663d7a689e582346cba373da221d53bd4e0212d062576629f1691f09948dc39f。训练、验证、原始文件及基座权重逐文件 SHA-256 见 configs/assets-sha256.txt。Qwen3、Qwen2.5、GLM 权重提交前缀分别为 7c9709d2、077a6aff、264d65dc，完整版本见 docs/reproducibility.md。

运行 python -m src.analysis.stats 可复算历史统计。补充训练运行 python scripts/run_extension.py，子样本按种子 42、43、44 无放回抽取，Qwen3 使用秩 16、学习率 0.0001、批量 16、两轮训练；BERT 使用学习率 0.00002、批量 32、最多五轮，按验证分数选取权重。输入测试行序从零起算。

逐条预测和指标按运行名分别存入 outputs/predictions/*.csv 与 outputs/metrics/*.json。命令、日志摘要、校验值及高精度复核见 outputs/analysis/extension/。新增日志在 logs/extension/，适配器在 outputs/checkpoints/。历史日志另存于加密备份 undergrad-thesis-crw-core-20261013.7z，原有微调未保存适配器。

同系列量化实验用 scripts/fetch_scale.py 下载小规模基座，逐文件版本和哈希见 configs 下的 Qwen3-1.7B.json 和 Qwen3-4B.json。执行 scripts/run_scale.py 复算七档并补两组量化训练。分析目录中 sample_size_repeated.json 提供逐档区间，extension 下的 classes.csv、sensitivity.json、scale.json 分别记录全部运行的类别指标、稳健性分析和同系列消融。

本轮使用生成式人工智能辅助编写分析代码、核对数值与修订文稿。第 4.9 节的错误率和配对结果可通过 python -m src.analysis.paired_errors 从种子 42 的预测文件复算，结果见 outputs/analysis/extension/paired_errors.json。
