# 参考文献存在性与元数据核验（arXiv/DOI）

核验对象是 `outputs/analysis/current_review_references.json` 中指定的 15 条记录：**[5, 12, 13, 14, 15, 16, 17, 18, 19, 20, 26, 33, 34, 36, 37]**。逐条访问了 arXiv 官方 abstract 页面；ID 20 同时访问了 DOI 注册记录（Crossref），并记录了 DOI 跳转到出版方页面时的抓取限制。核验重点是链接是否指向该论文、题名、作者、首发/提交年份与 ID 是否对应，不把 HTTP 200 单独视为存在性证据。

总体结果：15 条链接均指向与引用题名相符的真实论文或期刊文章；未发现错链。14 条 arXiv 记录和 1 条 DOI 记录均可确认存在。ID 20 的引用缺少 Crossref 提供的文章号/页码 9282；ID 26、33、37 的引用年份是首发/提交年份，而页面存在后续修订或会议信息，这属于年份口径说明，不是错链。

| ID | 引用对象 | 状态 | 核验来源 | 需要注意的事项 |
|---:|---|---|---|---|
| 5 | Qwen3 Technical Report | existence confirmed | [arXiv:2505.09388](https://arxiv.org/abs/2505.09388) | 摘要支持 0.6B–235B、思考/非思考模式和 119 种语言；“中文表现突出”不是摘要直接结论。 |
| 12 | FinBERT: Financial Sentiment Analysis with Pre-trained Language Models | existence confirmed | [arXiv:1908.10063](https://arxiv.org/abs/1908.10063) | Dogu Araci 单作者；题名、年份和 ID 一致。 |
| 13 | Scaling Laws for Neural Language Models | existence confirmed | [arXiv:2001.08361](https://arxiv.org/abs/2001.08361) | 题名、作者、2020 首发年份和 ID 一致。 |
| 14 | BloombergGPT: A Large Language Model for Finance | existence confirmed | [arXiv:2303.17564](https://arxiv.org/abs/2303.17564) | 摘要支持 50B、363B 金融 token 与 345B 通用 token。 |
| 15 | Instruct-FinGPT | existence confirmed | [arXiv:2306.12659](https://arxiv.org/abs/2306.12659) | 摘要支持指令微调和相对监督模型/ChatGPT/LLaMA 的提升；综述中 LLaMA-7B、0.88 准确率需全文核对。 |
| 16 | Enhancing Financial Sentiment Analysis via Retrieval Augmented Large Language Models | existence confirmed | [arXiv:2310.04027](https://arxiv.org/abs/2310.04027) | 摘要支持指令预测器、外部检索和 15%–48% accuracy/F1 提升。 |
| 17 | FinGPT: Instruction Tuning Benchmark for Open-Source Large Language Models in Financial Datasets | existence confirmed | [arXiv:2310.04793](https://arxiv.org/abs/2310.04793) | 摘要支持 NER、情感、多任务和 zero-shot/unseen-task 基准；综述列出的具体模型族需全文核对。 |
| 18 | A Comparative Analysis of Fine-Tuned LLMs and Few-Shot Learning of LLMs for Financial Sentiment Analysis | existence confirmed | [arXiv:2312.08725](https://arxiv.org/abs/2312.08725) | 摘要支持 GPT-3.5 上下文学习与 250M–3B 微调模型比较，以及 shot 数增加无明显收益。 |
| 19 | Fine-tuning of lightweight large language models for sentiment classification on heterogeneous financial textual data | existence confirmed | [arXiv:2512.00946](https://arxiv.org/abs/2512.00946) | 摘要支持五数据集（含 Chinese Finance Sentiment）及 Qwen3/Llama3 方向；中文数据二分类和 F1≈0.97 未由摘要确认。 |
| 20 | Financial Sentiment Analysis with Large Language Models | existence confirmed | [DOI](https://doi.org/10.61173/gvntfv56)、[Crossref](https://api.crossref.org/works/10.61173/gvntfv56)、[出版方文章页](https://fe.deanfrancis.press/article/view/301) | Crossref 给出卷 3 期 6、2025-12-19、文章/页码 9282；当前引用省略 9282。Crossref 摘要出现 “Owen-3-8B” 和 “FiOASA” 疑似转录错误，出版方 PDF 应复核。 |
| 26 | Uncertainty quantification in fine-tuned LLMs using LoRA ensembles | existence confirmed | [arXiv:2402.12264](https://arxiv.org/abs/2402.12264) | 2024 是首发年份，页面标注 ICLR 2025 workshop；摘要支持 LoRA ensemble、不确定性和过拟合知识保留。综述关于后期置信度/校准误差的具体表述需全文核对。 |
| 33 | FinGPT: Open-Source Financial Large Language Models | existence confirmed | [arXiv:2306.06031](https://arxiv.org/abs/2306.06031) | 2023 首发、2025 修订；题名、作者和 ID 一致。摘要支持数据策展、LoRA、金融应用。 |
| 34 | BBT-Fin: Comprehensive Construction of Chinese Financial Domain Pre-trained Language Model, Corpus and Benchmark | existence confirmed | [arXiv:2302.09432](https://arxiv.org/abs/2302.09432) | 摘要支持 BBT-FinT5、约 300GB 语料和六数据集 BBT-CFLEB；FinFE、8000/1000/1000 和具体准确率需全文核对。 |
| 36 | Chinese Fine-Grained Financial Sentiment Analysis with Large Language Models | existence confirmed | [arXiv:2306.14096](https://arxiv.org/abs/2306.14096) | 这是 FinChina SA 实体级细粒度、企业预警任务，不等同于论文使用的 FinFE 中文社交媒体三分类任务。 |
| 37 | A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification | existence confirmed | [arXiv:2107.07511](https://arxiv.org/abs/2107.07511) | 2021 是首发年份，2022 年有修订；摘要支持分布无关、非渐近的边际覆盖保证（例如 90%）。 |

## 逐条证据

### ID 5

- **正确元数据**：An Yang, Anfeng Li, Baosong Yang, Beichen Zhang, Binyuan Hui, Bo Zheng, Bowen Yu, Chang Gao, Chengen Huang, Chenxu Lv, Chujie Zheng, Dayiheng Liu, Fan Zhou, Fei Huang, Feng Hu, Hao Ge, Haoran Wei, Huan Lin, Jialong Tang, Jian Yang, Jianhong Tu, Jianwei Zhang, Jianxin Yang, Jiaxi Yang, Jing Zhou, Jingren Zhou, Junyang Lin, Kai Dang, Keqin Bao, Kexin Yang, Le Yu, Lianghao Deng, Mei Li, Mingfeng Xue, Mingze Li, Pei Zhang, Peng Wang, Qin Zhu, Rui Men, Ruize Gao, Shixuan Liu, Shuang Luo, Tianhao Li, Tianyi Tang, Wenbiao Yin, Xingzhang Ren, Xinyu Wang, Xinyu Zhang, Xuancheng Ren, Yang Fan, Yang Su, Yichang Zhang, Yinger Zhang, Yu Wan, Yuqiong Liu, Zekun Wang, Zeyu Cui, Zhenru Zhang, Zhipeng Zhou, Zihan Qiu；2025；arXiv:2505.09388。
- **证据摘录**：官方页显示 “Submitted on 14 May 2025”；摘要称 Qwen3 覆盖 0.6B–235B 的 dense/MoE 模型，并将多语言支持扩展到 119 种语言。
- **综述一致性**：文献综述第 55 行的规模范围一致；“中文理解方面表现突出”应作为综述判断，不应伪装成该摘要的直接实验结论。

### ID 12

- **正确元数据**：Dogu Araci；2019；arXiv:1908.10063。
- **证据摘录**：官方页显示 “Submitted on 27 Aug 2019”；摘要称 FinBERT 是基于 BERT 的金融领域模型，并在两个金融情感数据集的各项测量指标上取得改进。
- **综述一致性**：题名、作者、年份和链接一致。

### ID 13

- **正确元数据**：Jared Kaplan, Sam McCandlish, Tom Henighan, Tom B. Brown, Benjamin Chess, Rewon Child, Scott Gray, Alec Radford, Jeffrey Wu, Dario Amodei；2020；arXiv:2001.08361。
- **证据摘录**：官方页显示 “Submitted on 23 Jan 2020”；摘要称语言模型交叉熵损失随模型规模、数据规模和训练计算量呈幂律变化，并指出更大模型具有更高样本效率。
- **综述一致性**：题名、作者首列、年份和链接一致。

### ID 14

- **正确元数据**：Shijie Wu, Ozan Irsoy, Steven Lu, Vadim Dabravolski, Mark Dredze, Sebastian Gehrmann, Prabhanjan Kambadur, David Rosenberg, Gideon Mann；2023；arXiv:2303.17564。
- **证据摘录**：官方页显示 “Submitted on 30 Mar 2023”；摘要称 BloombergGPT 为 50B 参数模型，使用 363B 金融 token 和 345B 通用 token。
- **综述一致性**：文献综述第 59 行对规模和金融/通用混合语料的概括与摘要一致。

### ID 15

- **正确元数据**：Boyu Zhang, Hongyang Yang, Xiao-Yang Liu；2023；arXiv:2306.12659。
- **证据摘录**：官方页显示 “Submitted on 22 Jun 2023”；摘要称将少量有监督金融情感数据转为指令数据，再微调通用 LLM，并报告优于监督模型、ChatGPT 和 LLaMA 的结果。
- **需要复核**：综述第 67 行把模型写成 LLaMA-7B，并给出 Twitter 金融新闻准确率 0.88；这些细节不在摘要中，当前审计只确认论文存在及摘要方向，不能仅凭摘要确认该数字。

### ID 16

- **正确元数据**：Boyu Zhang, Hongyang Yang, Tianyu Zhou, Ali Babar, Xiao-Yang Liu；2023；arXiv:2310.04027。
- **证据摘录**：官方页显示首发 6 Oct 2023、修订 4 Nov 2023；摘要称方法包含 instruction-tuned predictor 和从可靠外部来源检索上下文的模块，并报告 accuracy/F1 15%–48% 提升。
- **综述一致性**：综述第 67 行的 RAG 概括一致。

### ID 17

- **正确元数据**：Neng Wang, Hongyang Yang, Christina Dan Wang；2023；arXiv:2310.04793。
- **证据摘录**：官方页显示首发 7 Oct 2023、修订 11 Nov 2023；摘要称基准覆盖 NER、情感、多任务和未见任务 zero-shot 能力。
- **需要复核**：综述第 67 行列出 LLaMA2、Falcon、BLOOM、MPT、ChatGLM2、Qwen 等具体模型，官方摘要没有列出这些名称，需以全文确认。

### ID 18

- **正确元数据**：Sorouralsadat Fatemi, Yuheng Hu；2023；arXiv:2312.08725。
- **证据摘录**：官方页显示 “Submitted on 14 Dec 2023”；摘要称比较 GPT-3.5 上下文学习与 250M–3B 参数微调模型，并发现 zero-shot/one-shot 可达到可比结果，增加 shot 数未见性能提升。
- **综述一致性**：综述第 67 行概括一致。

### ID 19

- **正确元数据**：Alvaro Paredes Amorin, Andre Python, Christoph Weisser；2025；arXiv:2512.00946。
- **证据摘录**：官方页显示 “Submitted on 30 Nov 2025”；摘要称比较 FinBERT、DeepSeek-LLM 7B、Llama3 8B Instruct 和 Qwen3 8B，覆盖五个公开数据集，包括 Chinese Finance Sentiment，并指出 Qwen3 8B/Llama3 8B 在多数场景表现最好，即使使用 5% 训练数据。
- **需要复核**：综述第 69 行的“中文数据二分类”“F1 0.97”不是摘要内容，不能在当前摘要级核验中确认。

### ID 20

- **正确元数据**：Xinyu Cheng；2025；DOI `10.61173/gvntfv56`；Finance & Economics，vol. 3, issue 6，published online 19 Dec 2025，article/page 9282；Dean & Francis Press。
- **证据摘录**：Crossref 官方 DOI 注册记录返回题名、作者、DOI、期刊、卷期和日期；摘要称 LoRA/QLoRA 微调 Llama-3.1-8B 与文本中写作 `Owen-3-8B` 的模型，评估 Financial PhraseBank 和 FiQA-SA。
- **链接情况**：DOI 指向 `https://fe.deanfrancis.press/article/view/301`。抓取工具在 DOI 跨域重定向处停止，因此未把出版方页面正文作为独立成功抓取证据；Crossref 记录仍确认 DOI 与文章对应。
- **需要修订/核对**：当前综述和清单省略文章号/页码 9282；Crossref 摘要中的 “Owen-3-8B” 与 “FiOASA” 很可能是记录转录错误，出版方 PDF 应核对后再定稿。

### ID 26

- **正确元数据**：Oleksandr Balabanov, Hampus Linander；2024（首发）；arXiv:2402.12264。
- **证据摘录**：官方页显示首发 19 Feb 2024、修订 20 May 2025；摘要称以 Mistral-7B 和三个多选数据集研究 LoRA ensemble 的不确定性量化，并报告过拟合阶段的已获知识保留。
- **需要复核**：当前综述第 89 行写“训练后期错误预测越来越自信、校准误差上升”，比摘要的直接表述更强；应查看全文对应实验后再保留该因果/趋势描述。页面另注明接受 ICLR 2025 workshop，引用 2024 作为 arXiv 首发年份是合理的。

### ID 33

- **正确元数据**：Hongyang Yang, Xiao-Yang Liu, Christina Dan Wang；2023（首发）；arXiv:2306.06031。
- **证据摘录**：官方页显示首发 9 Jun 2023、修订 15 Nov 2025；摘要称 FinGPT 采取 data-centric approach，包含自动数据策展和轻量级 LoRA，并展示金融应用。
- **综述一致性**：题名、作者、年份、ID及“开源 FinGPT/LoRA”定位一致。

### ID 34

- **正确元数据**：Dakuan Lu, Hengkui Wu, Jiaqing Liang, Yipei Xu, Qianyu He, Yipeng Geng, Mengkun Han, Yingsi Xin, Yanghua Xiao；2023；arXiv:2302.09432。
- **证据摘录**：官方页显示首发 18 Feb 2023、修订 26 Feb 2023；摘要称 BBT-FinT5、约 300GB BBT-FinCorpus 和覆盖六个理解/生成数据集的 BBT-CFLEB。
- **需要复核**：综述第 77 行关于 FinFE、8000/1000/1000 划分和 GPT2/T5/FinBERT 准确率的细节不在官方摘要中；本审计确认论文与链接，不把这些细节标为已核实。

### ID 36

- **正确元数据**：Yinyu Lan, Yanru Wu, Wang Xu, Weiqiang Feng, Youhao Zhang；2023；arXiv:2306.14096。
- **证据摘录**：官方页显示首发 25 Jun 2023、修订 15 Sep 2023；摘要称 FinChina SA 是面向企业预警的实体级细粒度中文金融情感数据集，并评测开源 LLM。
- **范围警告**：该文献支持“中文细粒度金融情感资源”这一背景，不能直接作为 FinFE 中文社交媒体三分类的同任务证据；两者标签粒度和应用场景不同。

### ID 37

- **正确元数据**：Anastasios N. Angelopoulos, Stephen Bates；2021（首发）；arXiv:2107.07511。
- **证据摘录**：官方页显示首发 15 Jul 2021、修订 7 Dec 2022；摘要称 conformal prediction 在无分布假设下提供显式、非渐近的预测集合/区间覆盖保证，例如用户指定的 90%，并适用于 NLP。
- **综述一致性**：用于解释边际覆盖和 90% 目标的引用方向一致；需继续保持“边际覆盖”与条件单例保证的区别。

## 审计边界

本次工作核对了论文是否存在、链接是否指向目标记录、官方元数据和摘要层面的主要主题一致性。对综述中需要正文表格、数据集标签分布、具体模型名称或具体数值才能确认的句子，已在对应条目标注“需全文核对”，没有把摘要未出现的数字当作已验证事实。未修改 Word、开题报告、文献综述或论文正文。
