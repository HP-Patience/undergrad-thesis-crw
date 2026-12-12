"""Fill the school's existing proposal template, preserving every non-document ZIP part.

Run this file to rebuild ONLY the proposal. Hierarchy follows the school's original
（一） / 1. / （1） examples; explicit numbering avoids continuation across cells.
"""
from __future__ import annotations
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile
import re
from lxml import etree
from docx import Document

ROOT = Path(__file__).resolve().parents[2]
TITLE = '基于LoRA微调的大语言模型中文金融情感分类研究'
BASE = ROOT / 'outputs/analysis/converted-report-templates/_开题模板源副本.docx'
SOURCE = ROOT / 'outputs/final' / f'开题报告_{TITLE}.docx'
OUT = ROOT / 'outputs/final' / f'开题报告_模板就地填充_{TITLE}.docx'
QA = ROOT / 'outputs/analysis/开题报告_四级编号核验.txt'
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W}
def q(tag): return '{' + W + '}' + tag

def text(p): return ''.join(p.xpath('.//w:t/text()', namespaces=NS))
def prop(parent, tag, **attrs):
    el = parent.find(q(tag))
    if el is None: el = etree.SubElement(parent, q(tag))
    for k, v in attrs.items(): el.set(q(k), str(v))
    return el


def content_rows(source):
    ps = [p.text.strip() for p in source.paragraphs]
    def get_section(a, b):
        start = next(i for i, x in enumerate(ps) if x.startswith(a))
        end = next(i for i, x in enumerate(ps[start+1:], start+1) if x.startswith(b))
        return [x for x in ps[start+1:end] if x]
    background = get_section('一、选题背景', '二、国内外研究现状')
    # Keep the existing literature summaries but give them their own correct location.
    related = get_section('二、国内外研究现状', '三、研究内容与研究问题')
    related = [x for x in related if not x.startswith('（')]
    related = related[:-1]  # replace the outdated scope statement, not the source studies
    refs = [x for x in ps if re.match(r'^\[\d+\]', x)]
    questions = [(r.cells[0].text, r.cells[1].text) for r in source.tables[4].rows[1:]]
    timeline = [(r.cells[0].text, r.cells[1].text) for r in source.tables[5].rows[1:]]
    rows = [[] for _ in range(5)]
    def add(row, kind, *lines):
        rows[row].extend((kind, line) for line in lines)
    add(0, 'h1', '一、选题的背景与意义：')
    add(0, 'h2', '（一）选题背景')
    add(0, 'body',
        '金融社交媒体中的投资者情绪与市场收益、成交量及波动率存在关联。中文股吧等平台文本口语化强，包含股市黑话、反讽及混合态度；积极、中性、消极三类的边界并不总是清晰，情感识别需要结合上下文和领域语义。',
        '大语言模型具备较强的语义理解能力，但全参数微调成本较高。LoRA 以低秩参数近似权重更新，QLoRA 进一步使用量化降低显存需求。模型是否优于传统方法、概率是否可靠及结论适用到何种范围，仍需在统一数据和统计口径下检验。')
    add(0, 'h2', '（二）国内外研究现状')
    for i, (heading, paragraph) in enumerate([
        ('金融文本情感分析', 'Tetlock 的研究揭示了媒体悲观情绪与市场变化的联系[1]；Loughran 和 McDonald 指出通用情感词典在金融语境中存在误判[2]。Financial PhraseBank 提供了常用英文基准[3]，其结果不能直接外推至中文社交媒体。'),
        ('预训练语言模型与中文基准', 'Transformer 与 BERT 推动了预训练模型的发展[4-5]，FinBERT 将其用于金融文本[6]。中文 RoBERTa 和 BBT-CFLEB 中的 FinFE 为本研究提供了编码器基线和中文金融三分类数据[7-8]。'),
        ('大语言模型与参数高效微调', 'BloombergGPT、FinGPT 等探索了大模型在金融领域的应用[11-13]。LoRA、QLoRA 及 LlamaFactory 降低了微调成本[14-16]；已有研究的任务语言、类别及实验重复条件仍存在差异[23-24]。'),
        ('模型比较与置信度可靠性', '配对检验、Bootstrap 与多重校正可区分性能点估计和统计证据[18-21]；温度缩放、选择性预测关注概率质量与拒识权衡[22,26-27]。中文金融三分类仍需结合数据审计、训练波动和失效分析开展评价。'),
    ], 1):
        add(0, 'h3', f'{i}. {heading}')
        add(0, 'body', paragraph)
    add(0, 'h2', '（三）研究意义')
    add(0, 'body',
        '从统计学角度看，本研究将数据审计、多随机种子比较、配对检验和置信区间结合起来，分别考察训练随机性与测试样本抽样不确定性，避免仅凭一次实验的指标高低判断模型优势。',
        '从应用角度看，本研究围绕中文金融社交媒体的积极、中性、消极三分类，比较模型效果和计算资源需求，并区分概率校准、选择性预测与保形覆盖的决策含义，为模型选择和人工复核提供依据。研究结论限定于当前数据集和实验条件，不直接作为交易决策或跨市场泛化的保证。')

    add(1, 'h1', '二、研究的基本内容与拟解决的主要问题：')
    add(1, 'h2', '（一）研究的基本内容')
    add(1, 'body', '以中文金融社交媒体情感三分类任务为对象，围绕数据质量、模型比较、预测可靠性和失效边界形成可复核的评价框架，研究内容分为以下四项。')
    add(1, 'h3', '1. 数据审计与预处理')
    add(1, 'h4', '（1）重复、标签冲突与数据曝光核查')
    add(1, 'body', '核查 FinFE 公开文件与原论文描述的规模差异，统计重复文本、冲突标签及跨文件重叠，记录归一化和清洗规则，审查开发阶段可能接触测试数据的问题。')
    add(1, 'h4', '（2）统一数据划分与描述性统计')
    add(1, 'body', '在固定清洗规则下形成统一的训练集、验证集和测试集，报告类别分布、文本长度及重复记录标签一致性，为所有模型建立可比较的数据基础。')
    add(1, 'h3', '2. 统一模型比较与统计推断')
    add(1, 'body', '比较 TF-IDF 逻辑回归、线性支持向量机、中文 RoBERTa 以及 Qwen3、Qwen2.5、GLM 等大语言模型的提示与 LoRA 微调方案。对主模型报告多个随机种子的结果，并使用同一测试集上的配对检验和 Bootstrap 区间评价性能差异。')
    add(1, 'h3', '3. 预测可靠性与决策分析')
    add(1, 'h4', '（1）置信度校准与选择性预测')
    add(1, 'body', '以 ECE、Brier 分数和 NLL 评价概率质量，分析温度缩放的作用，并绘制准确率与覆盖率之间的关系，考察把低置信度样本交由人工复核时的表现。')
    add(1, 'h4', '（2）保形预测与覆盖边界')
    add(1, 'body', '构建保形预测集合，分别报告整体覆盖率、集合大小和单元素集合的准确率，区分边际覆盖保证与单个预测的条件正确率，说明其所依赖的数据条件。')
    add(1, 'h3', '4. 失效边界与资源消融')
    add(1, 'body', '结合类别条件混淆、按固定规则抽取的错误案例以及样本量、LoRA 秩和量化精度的探索性消融，识别中性类、混合态度及上下文不足文本中的问题。资源与样本量消融按实际重复次数报告，单次结果仅作探索性证据，不写成已完成的系统性因果结论。')
    add(1, 'h2', '（二）拟解决的主要问题')
    names = ['性能优势是否可信', '置信度能够支持哪些决策', '模型在哪里失效及结论能外推到哪里']
    for i, ((rq, question), name) in enumerate(zip(questions, names), 1):
        add(1, 'h3', f'{i}. {name}（{rq}）')
        add(1, 'body', question)

    add(2, 'h1', '三、研究的方法与技术路线：')
    add(2, 'h2', '（一）研究的方法')
    add(2, 'h3', '1. 数据审计与统计描述')
    add(2, 'h4', '（1）数据来源及质量核查')
    add(2, 'body', '采用 BBT-CFLEB 基准中的 FinFE 数据集。原论文与公开文件的样本规模存在差异，公开文件共含 18177 条带标签记录，其中 train_list 为 16157 条、eval_list 为 2020 条。先核对文本和标签，再统计重复、冲突及跨文件重叠，不将原始记录数直接作为独立样本量。')
    add(2, 'h4', '（2）清洗、划分及描述性统计')
    add(2, 'body', '对文本进行 Unicode NFKC 归一化，删除文件内重复或冲突以及跨文件标签不一致的记录，训练池排除与测试文本重叠的样本，再从剩余训练池分层划分 10% 作为验证集。当前固定划分为训练集 8802 条、验证集 979 条、测试集 1713 条，所有比较使用相同划分。')
    add(2, 'h3', '2. 模型构建与参数高效微调')
    add(2, 'h4', '（1）传统模型与编码器基线')
    add(2, 'body', '采用 TF-IDF 特征与逻辑回归、线性支持向量机构建传统基线；采用中文 RoBERTa-wwm-ext 接分类层进行微调。模型选择与参数调整使用训练集和验证集，测试集用于最终比较。')
    add(2, 'h4', '（2）大模型提示与 LoRA 微调')
    add(2, 'body', '对 Qwen3 等模型设置零样本或少样本提示，并与指令格式的 LoRA 微调比较。LoRA 采用 W = W₀ + BA 的低秩更新形式，冻结基础权重 W₀，仅训练低秩参数。主实验设置 r = 16、α = 32、dropout = 0.05，使用随机种子 42、43、44；QLoRA 采用 4-bit 量化作资源消融，记录实际显存口径和重复次数。')
    add(2, 'h3', '3. 分类性能评价与统计推断')
    add(2, 'h4', '（1）评价指标与训练随机性')
    add(2, 'body', '以 Macro-F1 为主要指标，同时报告准确率和各类别 Precision、Recall、F1。主模型按随机种子分别报告结果及均值、波动，避免把训练重复和测试样本重复视作同一类独立观测。')
    add(2, 'h4', '（2）配对比较与多重校正')
    add(2, 'body', '在同一测试集上实施 McNemar 检验，并用配对 Bootstrap 估计 Macro-F1 差值区间。主比较的五个模型形成十对比较，McNemar 检验使用 Holm 校正，Bootstrap 区间使用 Bonferroni 调整；重采样次数为 50000，随机数种子为 20261012。点估计较高与差异达到显著性分别表述，不把未检出差异解释为模型等效。')
    add(2, 'h3', '4. 置信度可靠性与决策评价')
    add(2, 'h4', '（1）概率校准与选择性预测')
    add(2, 'body', '根据预测概率计算 ECE、Brier 分数和 NLL，采用五折温度交叉拟合进行内部校准评价，并按置信度阈值统计覆盖率与保留样本准确率。该评价发生于当前测试分布内部，不作为独立部署校准的证据。')
    add(2, 'h4', '（2）保形集合及其适用条件')
    add(2, 'body', '评价保形预测的整体覆盖率、平均集合大小、单元素比例及对应准确率。约 90% 的整体边际覆盖不意味着每个单元素预测均有 90% 的条件正确率，报告中分别说明各项指标和交换性等适用条件。')
    add(2, 'h3', '5. 错误分析与资源消融')
    add(2, 'body', '使用混淆矩阵和按固定 SHA256 规则抽取的案例分析中性边界、反讽、混合态度和上下文不足等现象；案例用于描述错误模式，不作因果归因。样本量、LoRA 秩、量化精度等消融记录运行配置、训练耗时和框架分配显存，明确单次实验及缺少外部测试的局限。')
    add(2, 'h2', '（二）技术路线')
    for i, (heading, desc) in enumerate([
        ('数据获取与审计', '获取公开 FinFE 文件，核对样本规模、重复文本、标签冲突和开发曝光，保存清洗记录。'),
        ('固定划分与基线构建', '形成统一训练、验证和测试集，完成描述性统计，构建 TF-IDF 与 RoBERTa 基线。'),
        ('大模型训练与预测留存', '完成提示实验及 LoRA 微调，固定种子和配置，保存逐样本预测与概率。'),
        ('围绕三个研究问题开展评价', 'RQ1 比较性能与统计证据；RQ2 分析概率校准、选择性预测和保形覆盖；RQ3 分析类别混淆、错误案例和资源消融。'),
        ('结果复核与论文撰写', '核对数据、图表、运行记录和统计口径，区分主实验与探索性证据，在单数据集和有限重复的条件下形成结论。'),
    ], 1):
        add(2, 'h3', f'{i}. {heading}')
        add(2, 'body', desc)

    add(3, 'h1', '四、研究的总体安排和进度：')
    add(3, 'body', '按学院毕业设计（论文）安排推进，现有实验与稿件在各节点前复核完善。未完成的补充实验按实际进展记录，不预写为已完成成果；如学院调整安排，以最新通知为准。')
    for i, (date, work) in enumerate(timeline, 1):
        add(3, 'h3', f'{i}. {date}')
        add(3, 'body', work + '。')
    add(4, 'h1', '五、主要参考文献：')
    add(4, 'ref', *refs)
    assert len(refs) == 27 and len(questions) == 3 and len(timeline) == 11
    return rows


def format_paragraph(p, line, kind, sample):
    old = p.find(q('pPr'))
    # Preserve any paragraph section boundary; other properties follow the matching sample.
    section = deepcopy(old.find(q('sectPr'))) if old is not None and old.find(q('sectPr')) is not None else None
    for ch in list(p): p.remove(ch)
    spr = sample.find(q('pPr'))
    ppr = deepcopy(spr) if spr is not None else etree.Element(q('pPr'))
    for name in ['pStyle', 'numPr', 'outlineLvl', 'ind', 'rPr', 'spacing', 'keepNext', 'keepLines', 'pageBreakBefore']:
        for el in list(ppr.findall(q(name))): ppr.remove(el)
    if section is not None: ppr.append(section)
    p.append(ppr)
    prop(ppr, 'spacing', before=0, after=0, line=440 if kind=='h1' else 300, lineRule='exact' if kind=='h1' else 'auto')
    # The numbered level-3 sample uses a 420 twip left indent; level 4 and body
    # use a 420 twip first-line indent. Level 2 begins at the cell text edge.
    ind = prop(ppr, 'ind', left=420 if kind in {'h3', 'ref'} else 0, right=0)
    if kind in {'body', 'h4'}:
        ind.set(q('firstLine'), '420'); ind.set(q('firstLineChars'), '200')
    elif kind=='ref':
        ind.set(q('hanging'), '420')
    else:
        ind.set(q('firstLine'), '0'); ind.set(q('firstLineChars'), '0')
    prop(ppr, 'jc', val='left' if kind in {'h1','h2','h3','h4','ref','empty'} else 'both')
    prop(ppr, 'snapToGrid', val='0')
    prop(ppr, 'keepNext', val='1' if kind in {'h1','h2','h3','h4'} else '0')
    prop(ppr, 'pageBreakBefore', val='0')
    if kind in {'body','ref'}: prop(ppr, 'keepLines')
    if kind != 'empty': prop(ppr, 'widowControl')
    r=etree.SubElement(p, q('r')); rp=etree.SubElement(r, q('rPr'))
    prop(rp, 'rFonts', ascii='Times New Roman', hAnsi='Times New Roman', eastAsia='楷体_GB2312' if kind=='h1' else '宋体', cs='Times New Roman')
    prop(rp, 'sz', val=24 if kind=='h1' else 21)
    prop(rp, 'szCs', val=24 if kind=='h1' else 21)
    prop(rp, 'color', val='000000')
    prop(rp, 'b', val='1' if kind=='h1' else '0')
    if kind=='empty':
        prop(ppr,'spacing',before=0,after=0,line=20,lineRule='exact')
        prop(rp,'sz',val=2); prop(rp,'szCs',val=2)
    t=etree.SubElement(r, q('t')); t.text=line
    if line[:1].isspace() or line[-1:].isspace(): t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')


def fill_proposal():
    source=Document(SOURCE)
    with ZipFile(BASE) as z:
        original={info.filename:z.read(info.filename) for info in z.infolist()}
        infos=z.infolist()
    root=etree.fromstring(original['word/document.xml'])
    tables=root.xpath('./w:body/w:tbl',namespaces=NS)
    cover, main=tables
    # Cover fields are edited in the original cells, never rebuilding a table.
    replacements={'初中几何定理的教学研究':TITLE,'张三三':'陈荣伟','李四四':'钱乐旦','23212345678':'23211040218'}
    for t in root.xpath('.//w:t',namespaces=NS):
        if t.text:
            for old,new in replacements.items(): t.text=t.text.replace(old,new)
    cover_rows=cover.findall(q('tr'))
    def cover_value(row, col, value, is_title=False):
        cell=cover_rows[row].findall(q('tc'))[col]
        ps=cell.findall(q('p')); p=ps[0]
        for node in list(p):
            if node.tag!=q('pPr'): p.remove(node)
        for extra in ps[1:]:
            for node in list(extra):
                if node.tag!=q('pPr'): extra.remove(node)
        r=etree.SubElement(p,q('r')); rp=etree.SubElement(r,q('rPr'))
        prop(rp,'rFonts',ascii='Times New Roman',hAnsi='Times New Roman',eastAsia='楷体_GB2312' if is_title else '宋体',cs='Times New Roman')
        prop(rp,'sz',val=28); prop(rp,'szCs',val=28); prop(rp,'color',val='000000')
        etree.SubElement(r,q('t')).text=value
    cover_value(0,1,TITLE,is_title=True)
    cover_value(1,1,'数理学院'); cover_value(1,3,'应用统计学')
    cover_value(2,1,'23统计2'); cover_value(2,3,'23211040218')
    cover_value(3,1,'陈荣伟'); cover_value(3,3,'钱乐旦')
    # Keep the already filled date rather than inventing a signature or review date.
    previous=Document(OUT) if OUT.exists() else None
    if previous is not None:
        prev_date=previous.tables[0].rows[4].cells[-1].text.strip()
        cells=cover_rows[4].findall(q('tc'))
        if prev_date and not text(cells[-1]).strip():
            p=cells[-1].find(q('p'))
            r=etree.SubElement(p,q('r')); etree.SubElement(r,q('t')).text=prev_date
    cells=[tr.find(q('tc')) for tr in main.findall(q('tr'))]
    all_original_ps=[[deepcopy(p) for p in c.findall(q('p'))] for c in cells]
    samples={'h1':all_original_ps[1][0], 'h2':all_original_ps[1][2], 'h3':all_original_ps[1][4], 'h4':all_original_ps[1][8], 'body':all_original_ps[0][1], 'ref':all_original_ps[0][1], 'empty':all_original_ps[0][1]}
    rows=content_rows(source)
    for tr in main.findall(q('tr'))[:5]:
        trpr=tr.find(q('trPr'))
        if trpr is None: trpr=etree.SubElement(tr,q('trPr'))
        prop(trpr,'cantSplit',val='0')
    for p in root.xpath('./w:body/w:p',namespaces=NS):
        if text(p)=='温州大学毕业设计（论文）开题报告':
            pp=prop(p,'pPr'); prop(pp,'keepNext',val='1')
    for tc, items in zip(cells[:5],rows):
        hosts=tc.findall(q('p'))
        for i,(kind,line) in enumerate(items):
            if i<len(hosts): p=hosts[i]
            else:
                p=etree.Element(q('p')); hosts[-1].addnext(p); hosts.append(p)
            format_paragraph(p,line,kind,samples[kind])
        # Retain surplus original paragraphs as empty nodes, not hidden placeholder text.
        for p in hosts[len(items):]: format_paragraph(p,'','empty',samples['empty'])
    # Keep the original sixth row and blank review area; normalize its label color.
    for run in cells[5].xpath('.//w:r',namespaces=NS):
        rp=prop(run,'rPr'); prop(rp,'color',val='000000')
    output=etree.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
    with ZipFile(OUT,'w') as z:
        for info in infos: z.writestr(info,output if info.filename=='word/document.xml' else original[info.filename])
    verify(rows, original)
    return OUT


def verify(rows, original):
    d=Document(OUT)
    assert len(d.tables)==2 and len(d.sections)==1
    body=d.tables[1]
    messages=['开题报告四级编号与模板核验','基准：'+str(BASE),'输出：'+str(OUT)]
    expected_titles=['一、选题的背景与意义：','二、研究的基本内容与拟解决的主要问题：','三、研究的方法与技术路线：','四、研究的总体安排和进度：','五、主要参考文献：']
    counts={k:0 for k in ['h1','h2','h3','h4','body','ref']}
    for ri,items in enumerate(rows):
        actual=[p for p in body.cell(ri,0).paragraphs if p.text]
        assert [p.text for p in actual]==[line for kind,line in items]
        assert actual[0].text==expected_titles[ri]
        for p,(kind,line) in zip(actual,items):
            counts[kind]+=1
            ppr=p._p.pPr; rpr=p.runs[0]._r.rPr
            assert '\n' not in p.text and '\r' not in p.text
            assert rpr.find(q('rFonts')).get(q('ascii'))=='Times New Roman'
            assert rpr.find(q('rFonts')).get(q('eastAsia'))==('楷体_GB2312' if kind=='h1' else '宋体')
            assert rpr.find(q('sz')).get(q('val'))==('24' if kind=='h1' else '21')
            assert rpr.find(q('color')).get(q('val'))=='000000'
            assert ppr.find(q('numPr')) is None  # only one explicit number
            if kind=='h2': assert re.match(r'^（[一二三四五六七八九十]+）',line) and ppr.find(q('ind')).get(q('left'))=='0'
            if kind=='h3': assert re.match(r'^\d+\. ',line) and ppr.find(q('ind')).get(q('left'))=='420'
            if kind=='h4': assert re.match(r'^（\d+）',line)
            if kind in {'h4','body'}: assert ppr.find(q('ind')).get(q('firstLineChars'))=='200'
            if kind!='h1': assert ppr.find(q('spacing')).get(q('line'))=='300' and ppr.find(q('spacing')).get(q('lineRule'))=='auto'
        # Each (一)/(二) restarts the third level; each third level restarts fourth.
        next3=next4=1
        for kind,line in items:
            if kind=='h2': next3=1; next4=1
            if kind=='h3':
                assert int(re.match(r'^(\d+)\.',line)[1])==next3
                next3+=1; next4=1
            if kind=='h4':
                assert int(re.match(r'^（(\d+)）',line)[1])==next4
                next4+=1
    alltext='\n'.join(p.text for p in d.paragraphs)+'\n'+'\n'.join(c.text for t in d.tables for row in t.rows for c in row.cells)
    for identity in [TITLE,'陈荣伟','23211040218','钱乐旦','数理学院','应用统计学']:
        assert identity in alltext,identity
    assert d.tables[0].rows[0].cells[-1].text==TITLE
    for unwanted in ['23212345678','数字用Time','研究内容1','研究方法1','如果还有下一级','此处段落开始','（顶格）','小四加粗','模板保留节点','张三三','李四四','RQ4','初中几何']:
        assert unwanted not in alltext,unwanted
    refs=[p.text for p in body.cell(4,0).paragraphs if p.text.startswith('[')]
    assert [int(re.match(r'^\[(\d+)\]',x)[1]) for x in refs]==list(range(1,28))
    for title in ['（一）研究的基本内容','（二）拟解决的主要问题']: assert title in body.cell(1,0).text
    for title in ['（一）研究的方法','（二）技术路线']: assert title in body.cell(2,0).text
    assert '国内外研究现状' not in body.cell(1,0).text
    assert '论文结构安排' not in body.cell(3,0).text
    with ZipFile(OUT) as z:
        changed=[name for name,data in original.items() if z.read(name)!=data]
    assert changed==['word/document.xml'],changed
    messages+=['四级格式：一、 → （一） → 1. → （1）','分类段落数：'+str(counts),'一级：楷体_GB2312、小四、加粗；正文：宋体五号，英文数字 Times New Roman','二级顶格；三级左缩进420 twip；四级和正文首行缩进2字；正文1.25倍行距','第二栏/第三栏固定小标题及内容归位：通过','各小节连续编号和重启：通过','参考文献[1]—[27]逐条成段：通过','原有表格/分节：2/1，保留；导师审核意见原行保留','仅word/document.xml改变，其他'+str(len(original)-1)+'个ZIP部件字节一致','视觉检查：待渲染（本脚本仅完成内容与结构检查）']
    QA.write_text('\n'.join(messages),encoding='utf-8')
    print('\n'.join(messages))

if __name__=='__main__': print(fill_proposal())
