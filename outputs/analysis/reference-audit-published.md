# 已发表参考文献原始来源核验

核验日期：2026-11-16。核验对象为当前综述参考文献中的 [2,4,6,7,8,9,10,11,21,22,23,24,25,27,28,32,35]，共 17 条。仅写本审计及同名 JSON，未修改任何 Word 文件。

结论：16 条获得出版社登记、正式会议论文集或作者官方仓库的正面证据；1 条 [24] Holm 仍缺可读原始记录，标为 `unverified`，但获得 OpenAlex 精确匹配的二级元数据支持。未发现已经证实的文献身份错误（`metadata_mismatch` 为 0）。`confirmed` 指核心文献身份与主要出版字段匹配，不代表每个缩写或出版地均已独立核实；[23] 出版地及 [27] 作者中间名的限制见下文。

## 逐条结论

|编号|状态|核实的主要元数据|原始来源及备注|
|---|---|---|---|
|[2]|confirmed|Paul C. Tetlock；Giving Content to Investor Sentiment: The Role of Media in the Stock Market；The Journal of Finance，2007，62(3):1139–1168|[出版社 DOI 登记](https://api.crossref.org/works/10.1111/j.1540-6261.2007.01232.x)。排除了同题 CFA Digest 摘要与 SSRN 版本。|
|[4]|confirmed|Brown、Mann、Ryder 等 31 位作者；Language Models are Few-Shot Learners；NeurIPS 2020，33:1877–1901|[官方 BibTeX](https://papers.nips.cc/paper_files/paper/2020/file/1457c0d6bfcb4967418bfb8ac142f64a-Bibtex.bib)。可补卷号 33；完整作者顺序在 JSON。|
|[6]|confirmed|Edward J. Hu、Yelong Shen、Phillip Wallis 等共 8 位；LoRA: Low-Rank Adaptation of Large Language Models；ICLR 2022|[会议官网](https://iclr.cc/virtual/2022/poster/6319)及[作者官方 Microsoft/LoRA 仓库](https://raw.githubusercontent.com/microsoft/LoRA/main/README.md)。作者仓库正文与 BibTeX 补证 J；不用猜造卷期页码。|
|[7]|confirmed|Dettmers、Pagnoni、Holtzman、Zettlemoyer；QLoRA: Efficient Finetuning of Quantized LLMs；NeurIPS 2023，36:10088–10115|[官方 BibTeX](https://papers.nips.cc/paper_files/paper/2023/file/1feb87871436031bdc0f2beaa62a049b-Bibtex-Conference.bib)。可补 DOI 10.52202/075280-0441。|
|[8]|confirmed|Tim Loughran、Bill McDonald；When Is a Liability Not a Liability? Textual Analysis, Dictionaries, and 10-Ks；The Journal of Finance，2011，66(1):35–65|[出版社 DOI 登记](https://api.crossref.org/works/10.1111/j.1540-6261.2010.01625.x)。DOI 内的 2010 不等于出版年；排除同题 CFA Digest 摘要。|
|[9]|confirmed|Malo、Sinha、Korhonen、Wallenius、Takala；Good debt or bad debt: Detecting semantic orientations in economic texts；JASIST，2014，65(4):782–796|[出版社 DOI 登记](https://api.crossref.org/works/10.1002/asi.23062)。2013 为在线日期；正式卷期引用保留 2014。|
|[10]|confirmed|Vaswani 等 8 位；Attention is All you Need；NeurIPS 2017，30:5998–6008|[官网 Metadata.json](https://papers.nips.cc/paper_files/paper/2017/file/3f5ee243547dee91fbd053c1c4a845aa-Metadata.json)明确页码。BibTeX 的 pages 为空不影响该正面证据；未混入同名 2025 记录。|
|[11]|confirmed|Devlin、Chang、Lee、Toutanova；BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding；NAACL-HLT 2019，Volume 1:4171–4186|[ACL Anthology](https://aclanthology.org/N19-1423/)。DOI 10.18653/v1/N19-1423；可展开论文集全名。|
|[21]|confirmed|Thomas G. Dietterich；Approximate Statistical Tests for Comparing Supervised Classification Learning Algorithms；Neural Computation，1998，10(7):1895–1923|[MIT Press DOI 登记](https://api.crossref.org/works/10.1162/089976698300017197)。|
|[22]|confirmed|Quinn McNemar；Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages；Psychometrika，1947，12(2):153–157|[出版社 DOI 登记](https://api.crossref.org/works/10.1007/BF02295996)。记录内 2025 的数字上线日期不得替代原刊 1947。|
|[23]|confirmed|Bradley Efron、Robert J. Tibshirani；An Introduction to the Bootstrap；1993 原版|[原版 DOI 登记](https://api.crossref.org/works/10.1007/978-1-4899-4541-9)正面确认 1993。现行商品页与另一 DOI 显示 1994，属于版本差异；出版地尚未从原版版权页确认。|
|[24]|unverified|待原始补证：Holm S；A simple sequentially rejective multiple test procedure；1979，6(2):65–70|[JSTOR](https://www.jstor.org/stable/4615733)和[Wiley 原刊目录](https://onlinelibrary.wiley.com/toc/14679469/1979/6/2)访问受阻。[OpenAlex 精确记录](https://api.openalex.org/works/W2121044470)支持 Sture Holm、1979、6:65–70，但 issue=null；详见下节。|
|[25]|confirmed|Chuan Guo、Geoff Pleiss、Yu Sun、Kilian Q. Weinberger；On Calibration of Modern Neural Networks；ICML 2017，PMLR 70:1321–1330|[PMLR 官方记录](https://proceedings.mlr.press/v70/guo17a.html)。可补卷号 70；官网未列 DOI。|
|[27]|confirmed|Crossref 作者名 C. Chow；On optimum recognition error and reject tradeoff；IEEE Transactions on Information Theory，1970，16(1):41–46|[IEEE DOI 登记](https://api.crossref.org/works/10.1109/TIT.1970.1054406)。现有 C K 中 K 未由该登记补证，不能据此擅改，也不能声称全部姓名细节核实。|
|[28]|confirmed|Yonatan Geifman、Ran El-Yaniv；Selective Classification for Deep Neural Networks；NeurIPS 2017，30:4878–4887|[官网 Metadata.json](https://papers.nips.cc/paper_files/paper/2017/file/4a8423d5e91fda00bb7e46540e2b0cf1-Metadata.json)。可补卷号和页码。|
|[32]|confirmed|Yiming Cui、Wanxiang Che、Ting Liu、Bing Qin、Ziqing Yang；Pre-Training With Whole Word Masking for Chinese BERT；IEEE/ACM TASLP，2021，29:3504–3514|[IEEE DOI 登记](https://api.crossref.org/works/10.1109/TASLP.2021.3124365)。未与近似题名的其他 BERT 论文混淆。|
|[35]|confirmed|Yaowei Zheng、Richong Zhang、Junhao Zhang、Yanhan Ye、Zheyan Luo；LlamaFactory: Unified Efficient Fine-Tuning of 100+ Language Models；ACL 2024，Volume 3: System Demonstrations:400–410|[ACL Anthology](https://aclanthology.org/2024.acl-demos.38/)。DOI 10.18653/v1/2024.acl-demos.38。|

## 需要保留的限制

1. **Holm [24] 原始证据未完成，不能称为虚构。** JSTOR 页面、PDF、RIS 为 Client Challenge；Wiley 目录为 403/验证页；Crossref 查询 10.2307/4615733 返回 404。补查 [LIBRIS 题名检索](https://libris.kb.se/xsearch?query=A%20simple%20sequentially%20rejective%20multiple%20test%20procedure&format=json)为 0 条；[OpenAlex](https://api.openalex.org/works/W2121044470)为精确匹配，支持题名、作者、年份、刊名、卷号和页码，但不提供第 2 期。OpenAlex 提供的大学域名扫描件原链接及 [HTTPS 落地地址](https://users.ime.usp.br/~abe/lista/pdf4R8xPVzCnX.pdf)均为 403，未能读到原文。二级支持已记录，`unverified` 特指原始来源未完成核验。
2. **Bootstrap [23] 不混版本。** [原版记录](https://api.crossref.org/works/10.1007/978-1-4899-4541-9)的 published-print=1993；[现行 Routledge 商品页](https://www.routledge.com/An-Introduction-to-the-Bootstrap/Efron-Tibshirani/p/book/9780412042317)标 1st Edition、Copyright 1994、456 Pages、Chapman & Hall；[另一电子 DOI](https://api.crossref.org/works/10.1201/9780429246593)也登记 1994。保留现有 1993，不把数字登记的 Boston 直接当作纸书原始出版地，更不在未读版权页时更正 New York。
3. **缺项与错误分开。** [4][7][10][25][28] 的卷号、页码补全属于书目完整性改善；没有证据把对应论文判为身份错误。[6] 作者中间名已由作者官方仓库补证；[27] 中间名 K 仍有限制。
4. **DOI 不猜造。** 官方条目未列 DOI 时保留空值；OpenAlex 给 Holm 的 DOI 字符串不能替代原刊或注册机构的正面确认。

JSON 同名文件包含每条完整作者顺序、已核实字段、URL、访问日期和逐项证据观察。未核验论文实验结果或正文论断是否被准确引用；本轮任务只核书目元数据与文献身份。
