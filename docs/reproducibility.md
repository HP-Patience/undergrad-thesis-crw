# 复现与资产说明

更新：2026-12-13。本文说明哪些内容在 Git 仓库中，哪些在 Release 或独立加密备份中，以及换电脑后如何恢复和核验。

## 1. 存放位置

| 内容 | 存放位置 | 说明 |
| --- | --- | --- |
| 代码、论文源稿、Word/PDF、预测与分析结果 | Git 仓库 | 公开仓库 |
| 实验环境锁定 | `requirements-lock.txt`、`environment.yml` | conda 环境 `thesis` |
| 工具环境锁定 | `requirements-runtime-lock.txt` 及第 3 节 | `runtime/python` 等 |
| 数据与模型校验值 | `configs/assets-sha256.txt` | 只有 SHA-256，没有文件内容 |
| 论文与实验快照 | Release `snapshot-20261013` | 见第 7 节 |
| FinFE 数据、完整日志、`.claude/`、Git 历史包 | 独立加密备份 | 见第 8 节 |
| 基座模型 | 从上游重新下载 | 见第 4 节，按校验值核对 |
| `runtime/` | 按第 3 节重建 | 不进入仓库、Release 或核心备份 |
| LoRA 微调权重 | 历史运行未保存；新运行可用 `--save-adapter` 保存到 `outputs/checkpoints/`（不入库） | 见第 6 节 |

## 2. 实验环境

记录对象为 conda 环境 `thesis`。2026-10-13 导出的关键版本与 `logs/setup_env*.log` 中的安装记录一致：

- Python 3.11.16；torch 2.7.1+cu128（CUDA 12.8，cuDNN 9.7.1）
- transformers 5.17.0、peft 0.21.0、accelerate 1.15.0、bitsandbytes 0.50.2
- scikit-learn 1.9.1、statsmodels 0.15.0、scipy 1.17.1、numpy 2.4.6、pandas 3.0.6、datasets 5.0.1、modelscope 1.40.1
- 硬件与系统：NVIDIA GeForce RTX 3090 24 GB，记录时驱动 596.49；Windows 10（10.0.19045）

重建方式（二选一）：

```bash
conda env create -f environment.yml

conda create -n thesis python=3.11.16
conda activate thesis
pip install -r requirements-lock.txt
```

`requirements.txt` 保留为宽松依赖说明；需要与论文实验一致时使用锁定文件。锁定版本能减少依赖差异，但不保证 GPU 计算逐位相同。

## 3. 本地工具环境

`runtime/` 约 7.5 GiB、99,365 个文件，按复制的离线工具使用，不自动启用。版本如下：

| 工具 | 版本 |
| --- | --- |
| Python（文档、图表和检查脚本） | 3.11.9，依赖见 `requirements-runtime-lock.txt` |
| Git | 2.52.0.windows.1 |
| Pandoc | 3.7.0.2 |
| MiKTeX / XeTeX | MiKTeX 25.12，XeTeX 4.16 |
| Node.js | 24.13.0 |
| draw.io | 28.2.5 |

重建时安装相同或兼容版本，再执行 `python -m pip install -r requirements-runtime-lock.txt`。训练和推理使用第 2 节的 `thesis` 环境，不使用 `runtime/python`。

## 4. 基座模型

三个大模型由 `modelscope download` 下载，并排除 `*.pth` 与 `original/*`（命令记录见 `logs/download_llms.sh`）。2026-10-13 核对时，本地全部文件与 ModelScope `master` 逐文件 SHA-256 和大小一致。

| 本地目录 | 上游 | 权重文件所在提交 | 核对时 master | 许可 | 大小 |
| --- | --- | --- | --- | --- | --- |
| `models/Qwen3-8B` | ModelScope `Qwen/Qwen3-8B` | `7c9709d23bd2136dac1d6ea1fe30f4107d681cd6` | `26028140`（2025-07-26） | Apache-2.0 | 15.3 GiB |
| `models/Qwen2.5-7B-Instruct` | ModelScope `Qwen/Qwen2.5-7B-Instruct` | `077a6aff06a7d75066ecc3abe12ce0d673873603` | `16c17498`（2025-02-26） | Apache-2.0 | 14.2 GiB |
| `models/glm-4-9b-chat-hf` | ModelScope `ZhipuAI/glm-4-9b-chat-hf` | `264d65dcf81b1454f6890d7fb5aa08ebff9117c5` | `cf7f3035`（2026-01-20） | GLM-4 模型许可（README 标注 `other`，以目录内 LICENSE 为准） | 17.5 GiB |
| `models/laya` | `laya==0.3.22` 下载的 Hugging Face 文件，提交 `55cf4c4ebb4ebe31b2550e8bdf3bd21b99753851` | — | — | Apache-2.0 | 654 MiB |

Laya 只用于 `src/laya/zeroshot.py` 的探索，不属于论文主实验。

重新下载并核对：

```bash
modelscope download --model Qwen/Qwen3-8B --local_dir models/Qwen3-8B --exclude "*.pth" "original/*"
modelscope download --model Qwen/Qwen2.5-7B-Instruct --local_dir models/Qwen2.5-7B-Instruct --exclude "*.pth" "original/*"
modelscope download --model ZhipuAI/glm-4-9b-chat-hf --local_dir models/glm-4-9b-chat-hf --exclude "*.pth" "original/*"
sha256sum -c --ignore-missing configs/assets-sha256.txt
```

如上游以后更新，以校验值为准；不一致时不能直接视为论文所用模型。

## 5. FinFE 数据

- 上游：`supersymmetry-technologies/BBT-FinCUGE-Applications` 的 `FinCUGE_Publish/finfe/`；该路径最后修改提交为 `03dc5aabd5b41bb7bdfc24b05c3983f1aa530bf7`（2022-09-22）。
- 本地 `data/raw/finfe/` 的三个文件与上游 `main` 当前文件的 Git blob 一致：

| 文件 | 记录数 | 字节 | Git blob |
| --- | --- | --- | --- |
| `train_list.json` | 16157（有标签） | 1,085,511 | `29998e5571cc664f3f8eb28cfd6caa054ba10028` |
| `eval_list.json` | 2020（有标签） | 135,818 | `bd5fbb00c1e0c84fc5a133f61e6e5d0eb16b3727` |
| `problem_list.json` | 2020（无标签，未使用） | 173,232 | `cb29779d74b119efeb0a73f8f5e8c93030aad421` |

- 处理后数据：`data/processed/finfe/` 为训练 8802、验证 979、测试 1713（`src/data/prepare_finfe.py`）；`data/processed/finfe_raw/` 为训练 14541、验证 1616、测试 2020，用于泄露对照（`src/data/prepare_raw.py`）。SHA-256 见 `configs/assets-sha256.txt`。
- 许可：2026-10-13 检查，上游仓库没有 GitHub 可识别的许可证文件，也未见独立数据许可。因此 FinFE 数据不放入 Release，只保存在独立加密备份中；公开或分享前需要另行确认使用条件。
- 注意：`outputs/predictions/*.csv` 含测试文本列 `text`。基线已公开，需由维护者核查历史版本的数据许可。新增预测改用从 0 开始的 test_row 索引，按已校验的 test.jsonl 顺序匹配，禁止提交完整数据、权重和原始日志。

重建时先运行 `python src/data/download_finfe.py`，再运行两个处理脚本（用法见脚本开头说明），最后用 `sha256sum -c --ignore-missing configs/assets-sha256.txt` 核对结果。

## 6. LoRA 微调权重

基线提交中的 17 次 LoRA/QLoRA 运行都没有保存 adapter：当时 `src/llm/run_llm.py` 的 `train_lora()` 只在内存中保留验证集最优的 LoRA 参数，用于测试集预测后结束；Git 历史中没有保存调用，本地也不存在 adapter 或训练状态文件。因此这 17 次历史运行没有可恢复的微调权重。

现有 `outputs/predictions/`（逐条概率）和 `outputs/metrics/` 足以支持论文中的统计分析，但不能在不重新训练的情况下对新文本推理。这 17 次运行合计约 31,312 秒（约 8.7 小时，RTX 3090）；GPU 非确定性可能使重新训练的结果与论文数字略有差异，是否重新训练需另行确认。

### 保存新运行的 adapter

2026-10-13 起，`src/llm/run_llm.py` 增加默认关闭的 `--save-adapter` 选项，只能与 `--mode lora` 一起使用：

```bash
python -m src.llm.run_llm --model models/Qwen3-8B --mode lora --seed 42 --save-adapter
```

- 训练结束后、测试集预测之前，把验证集最优的 LoRA 参数保存到 `outputs/checkpoints/<运行名>/`；运行名与结果文件名相同，如 `Qwen3-8B_lora_r16_s42`。
- 目录内容：`adapter_config.json`、`adapter_model.safetensors`、PEFT 自动生成的 `README.md`，以及记录命令参数、标签词、提示词、最佳验证 F1 和软件版本的 `training_meta.json`。
- 目标目录已存在且非空时，在读取数据和加载模型之前停止，不覆盖已有 adapter。
- 不加该选项时，训练、预测和结果文件与原来相同。
- adapter 只含 LoRA 参数（float32），r=16 时 Qwen3-8B 约 175 MB、Qwen2.5-7B 约 160 MB、GLM-4-9B 约 110 MB，不含基座模型。`outputs/checkpoints/` 不进入 Git；保存后应加入独立加密备份，或在许可允许时作为 Release 附件。

加载已保存的 adapter 做推理：

```python
from peft import PeftModel
from src.llm.run_llm import label_token_ids, load_model, predict_probs

tok, base = load_model("models/Qwen3-8B", load_4bit=False)  # QLoRA 运行改为 True
model = PeftModel.from_pretrained(base, "outputs/checkpoints/Qwen3-8B_lora_r16_s42")
probs = predict_probs(model, tok, texts, label_token_ids(tok))  # texts：待分类评论列表；列依次为消极、中性、积极
```

2026-10-13 的验证未进行训练：参数检查和覆盖保护已用命令行测试；在 CPU 微型模型上确认保存的 LoRA 张量与模型一致，重新加载后输出 logits 完全相同。该日期尚未在真实大模型运行；本轮 20 个真实适配器已保存并核验哈希，未将重新加载等同于训练重现。

## 7. Release

标签 `snapshot-20261013` 对应包含本文件的提交。附件包括论文 Word、LaTeX 预览 PDF、`outputs/` 结果包、脱敏后的关键实验与核验记录、环境清单和 `SHA256SUMS.txt`。

不包含：FinFE 数据、LoRA 权重、基座模型、`runtime/`、完整日志、修改前备份和第三方论文 PDF。下载全部附件后，在同一目录运行 `sha256sum -c SHA256SUMS.txt` 核对。

## 8. 独立加密备份

- 文件：`undergrad-thesis-crw-core-20261013.7z` 和同名 `.sha256` 文件；本机生成位置为 `D:\项目管理\undergrad-thesis-crw-backups\`。请复制到网盘或移动硬盘，至少保留一份不在这台电脑上的副本。
- 加密：7-Zip AES-256，同时加密文件名。密码由使用者本人设置，没有写入仓库、Release 或备份文件；遗失密码将无法恢复。
- 内容：`data/`、`logs/`、`.claude/`、`undergrad-thesis-crw.bundle`（全部分支与标签）、`BACKUP-MANIFEST-sha256.txt`、`BACKUP-README.txt`。
- 不含：基座模型、`runtime/`。

恢复步骤：

```bash
sha256sum -c undergrad-thesis-crw-core-20261013.7z.sha256
7z x undergrad-thesis-crw-core-20261013.7z -o恢复目录
cd 恢复目录
sha256sum -c BACKUP-MANIFEST-sha256.txt
git clone undergrad-thesis-crw.bundle undergrad-thesis-crw
```

然后把 `data/`、`logs/`、`.claude/` 复制回项目根目录，并在项目根目录运行 `sha256sum -c --ignore-missing configs/assets-sha256.txt`。

## 9. Agent 配置

`.claude/CLAUDE.md`（项目规则）和 `.claude/ars-install.json`（上游固定版本记录）进入仓库。`.claude/skills/` 与 `.claude/vendor/` 是 Academic Research Skills v3.23.0（提交 `d1e51716e53fc371727ea6164dd709fc8ea28c97`，CC BY-NC 4.0）的本地副本，不进入仓库；可从独立备份恢复，或按 `ars-install.json` 记录的版本重新获取。

## 9. 2026-12-12 补充实验与复核

使用历史 thesis 环境。先在独立目录校验 `configs/assets-sha256.txt` 的全部 70 项，不以忽略缺失文件的返回码当作成功。历史日志摘要指纹在 `outputs/analysis/extension/historical_logs.sha256`，核对对象为原机 18 个日志文件。完整备份按第 8 节恢复，历史适配器缺失。BERT 缓存使用 google-bert/bert-base-chinese 快照 8f23c25b06e129b6c986331a13d8d025a92cf0ea。新推理保留 float32，CSV 以 17 位有效数字输出；新预测用 test_row 代替文本。

在项目根目录执行，重做训练请另开干净副本并预先缓存模型；如仅复算已有预测，跳过训练和下载步骤。不要在正在训练的目录并发启动第二个队列。

```bash
python scripts/replay_extension.py
python -m src.analysis.extension
python -m src.analysis.error_audit
# 仅需要进行补充训练时：
python scripts/fetch_scale.py
python scripts/run_extension.py
python scripts/run_scale.py
# 只汇总已有的七档预测：
python -m src.analysis.sample_size
```

七档训练入口版本 275df0f。`outputs/analysis/extension/<运行名>.json` 记录命令、提交、起止时间、退出状态、日志摘要和文件哈希。`logs/extension/`、`outputs/checkpoints/` 需单独私存；本轮不声称历史加密包中已有新增文件。原三轮消融不纳入两轮学习曲线。全量复用主实验，其他六档使用同种子嵌套子样本。训练重复按种子区组；测试行配对重抽 10000 次，固定三次训练，七档 Bonferroni 区间，按规模升序报告首次下界不再为正的相邻网格；若无交界则不可识别。只有三个区组，重复测量模型假设难以验证，显著性分析为探索性。

文稿依次运行 `python scripts/build_draft.py`、`python scripts/md2docx.py docs/mcp-thesis-draft.md docs/thesis-draft.docx`、`python scripts/build_latex_preview.py`，在 docs/latex-preview 下 XeLaTeX 编译三遍。回根目录使用 Windows + Word 16、python-docx、pywin32 和 PyMuPDF 执行 `python scripts/school_word.py`、`python scripts/check_extension.py`、`python scripts/check_numbers.py`。学校版使用仓库 51063b2 的模板前置页，需有该 Git 对象；仅用于本项目。核对记录见 `outputs/analysis/extension/`。


## 10. 完成批次复核

原始训练执行入口从 275df0f 起未改变，逐次记录另含当时 HEAD。新增 36 次小样本训练、2 次 QLoRA 和 3 次零样本推理。完整报告包含 82 组预测（历史 41 组），classes.csv 按运行、类别报告 P/R/F1。运行 `python -m src.analysis.sensitivity` 同时检查本地私存资产和近重复、幂律、球形性下界；干净副本恢复数据后加 `--public-only` 复核公开证据。`python -m src.analysis.sample_size` 复算 42 组，`python -m src.analysis.extension` 汇总全部预测。`python scripts/check_extension.py` 复核论文结构、表格及主表与新增统计。新 CSV 与 JSON 按原始字节校验，Git 已关闭相应文件换行转换。学习曲线按 seed 42–44 分组，历史全量未重抽。量化权重运行时的 packed 参数计数不代表原始参数规模，以模型版本和实际可训练参数为准。计时包含加载、验证和预测，不能视为纯训练时长。


## 11. 双人编码与敏感性分析（2026-12-13）

运行 `python -m src.analysis.dual_coding` 从 `outputs/analysis/extension/coding_counts.json` 和历史种子 42 预测重算 `coding_results.json`。完整测试集的错误率按观测标签计算，错误率区间采用 Wilson 法；行顺序为消极、中性、积极，列顺序为误判、正确。匿名甲乙交叉表行为甲、列为乙。两份五类表均按 types 行、labels 列。成对评论重抽等价于对 25 个联合计数按经验概率做多项抽样。置换单独对每份原判保持行列边际，以相同随机种子 20261213、50000 次和加一修正计算，Holm 家族仅为这两项检验。两套原判均包含全部 307 条，未使用第三人裁决，`adjudicated=false` 与此对应。原有词面分析使用种子 20261212，单独报告。

首轮运行使用 Python 3.13、NumPy、SciPy、statsmodels，版本见 `coding_environment.json`。从保密原件构建另需 openpyxl；在受控副本运行 `python -m src.analysis.dual_coding --sources 甲.xlsx 乙.xlsx`（替换成实际路径），按 id 核对 v1、评论、理由及编码人。源表 SHA-256 按传入顺序记录，明细写入被忽略的 `logs/coding/first_pass.json`。匿名计数可重算表内统计，不能独立验证原件的采集过程。复算本稿不需要复核工作簿或 adjudicated.csv。
