"""Fill the original review template in place; only document.xml is changed."""
from __future__ import annotations
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile
import re
from lxml import etree
from docx import Document

ROOT = Path(__file__).resolve().parents[2]
TITLE = '基于LoRA微调的大语言模型中文金融情感分类研究'
BASE = ROOT/'outputs/analysis/converted-report-templates/_综述模板源副本.docx'
SOURCE = ROOT/'docs/literature-review.docx'
OUT = ROOT/'outputs/final'/f'文献综述_格式修订版_{TITLE}.docx'
QA = ROOT/'outputs/analysis/文献综述_格式修订核验.txt'
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W}
def q(x): return '{'+W+'}'+x
def txt(p): return ''.join(p.xpath('.//w:t/text()', namespaces=NS))
def child(parent, tag, **attrs):
    el=etree.SubElement(parent,q(tag))
    for k,v in attrs.items(): el.set(q(k),str(v))
    return el


def rewrite(p, text, kind, sample=None):
    """Keep the existing paragraph node, replace its text/format for its role."""
    oldpr=p.find(q('pPr'))
    sect=deepcopy(oldpr.find(q('sectPr'))) if oldpr is not None and oldpr.find(q('sectPr')) is not None else None
    for el in list(p): p.remove(el)
    pp=child(p,'pPr')
    heading=kind in {'h1','h2','refhead'}
    title=kind in {'title','subtitle'}
    child(pp,'keepNext',val=1 if heading or title else 0)
    child(pp,'keepLines',val=1 if kind!='empty' else 0)
    child(pp,'pageBreakBefore',val=1 if kind=='title' else 0)
    child(pp,'widowControl',val=1)
    # Explicit cancellation also prevents the reference-list style's auto labels.
    if kind=='ref':
        child(pp,'numPr'); child(pp.find(q('numPr')),'numId',val=0)
    child(pp,'snapToGrid',val=0)
    child(pp,'spacing',before=0,after=0,line=20 if kind=='empty' else 300,lineRule='exact' if kind=='empty' else 'auto')
    if kind=='body':
        child(pp,'ind',left=0,right=0,firstLine=420,firstLineChars=200)
    else:
        child(pp,'ind',left=0,right=0,firstLine=0,firstLineChars=0)
    child(pp,'jc',val='center' if title else ('both' if kind=='body' else 'left'))
    if kind=='h1' or kind=='refhead': child(pp,'outlineLvl',val=0)
    if kind=='h2': child(pp,'outlineLvl',val=1)
    if sect is not None: pp.append(sect)
    if not text: return
    r=child(p,'r'); rp=child(r,'rPr')
    font='黑体' if title or heading else '宋体'
    latin='黑体' if title or heading else 'Times New Roman'
    child(rp,'rFonts',ascii=latin,hAnsi=latin,eastAsia=font,cs=latin)
    child(rp,'b',val=1 if heading else 0); child(rp,'bCs',val=1 if heading else 0)
    child(rp,'color',val='000000')
    size=36 if title else (28 if kind in {'h1','refhead'} else 24 if kind=='h2' else 21)
    child(rp,'sz',val=size); child(rp,'szCs',val=size)
    child(rp,'lang',val='en-US',eastAsia='zh-CN')
    child(r,'t').text=text


def cover_value(tc,text):
    ps=tc.findall(q('p'))
    p=ps[0]
    # Preserve original paragraph spacing and cell properties, including merged cells.
    pr=p.find(q('pPr'))
    if pr is None: pr=etree.Element(q('pPr')); p.insert(0,pr)
    for el in list(p):
        if el is not pr: p.remove(el)
    for name in ['rPr','ind','jc']:
        for el in list(pr.findall(q(name))): pr.remove(el)
    child(pr,'ind',left=0,right=0,firstLine=0,firstLineChars=0)
    child(pr,'jc',val='center')
    r=child(p,'r'); rp=child(r,'rPr')
    child(rp,'rFonts',ascii='Times New Roman',hAnsi='Times New Roman',eastAsia='楷体_GB2312')
    child(rp,'b',val=0); child(rp,'color',val='000000'); child(rp,'sz',val=28); child(rp,'szCs',val=28)
    child(r,'t').text=text
    for extra in ps[1:]: rewrite(extra,'','empty')


def content():
    source=Document(SOURCE)
    ps=[p.text.strip() for p in source.paragraphs]
    rows=[]
    def add(kind,*lines): rows.extend((kind,line) for line in lines)
    add('h1','1 研究背景、研究意义')
    add('body',ps[6],ps[7],
        '本课题聚焦中文金融社交媒体文本的积极、中性和消极三分类。相关文献既涉及文本情绪的经济含义，也涉及分类模型和评价方法。对这些研究进行梳理，有助于区分模型指标的提升、统计证据的强弱与预测置信度的实际用途，并为统一数据划分、模型比较和错误分析提供依据。')
    add('h1','2 国内外研究现状和分析')
    add('h2','2.1 国外研究现状')
    add('body',ps[10],ps[16],ps[18])
    pretrain, chinese=ps[20].split('中文方面，',1)
    add('body',pretrain,ps[21])
    large,qwen=ps[24].split('此后开源大模型迅速发展，',1)
    add('body',large)
    bloom,fin=ps[26].split('Yang 等（2023）',1)
    add('body',bloom)
    peft,factory=ps[28].split('Zheng 等（2024）',1)
    add('body',peft,ps[30],ps[31],ps[32],ps[39],ps[41],ps[43])
    add('h2','2.2 国内研究现状')
    add('body',ps[12],ps[13],'中文预训练模型方面，'+chinese,
        '开源大模型方面，'+qwen,'金融领域模型方面，Yang 等（2023）'+fin,
        '在微调工具方面，Zheng 等（2024）'+factory,ps[34],ps[35],ps[36])
    add('h1','3 研究的发展趋势和展望')
    add('body',ps[45],
        '从现有文献看，金融情感分析正在从单一分类性能比较，逐步转向任务数据质量、资源成本和预测可靠性的综合评价。参数高效微调降低了大模型适配领域任务的成本，但不同论文使用的数据语言、标签体系和训练条件差异较大，已有结果仍需在统一条件下复核。',
        '在研究场景方面，已有大模型研究以英文任务居多，涉及中文的研究在二分类、细粒度标签和社交媒体三分类之间也存在差异。包含中性类、混合态度和股市口语的文本仍是需要关注的对象。',
        '在研究方法方面，单次训练的指标差异不足以充分说明模型优势。后续研究需要区分训练随机性与测试样本抽样不确定性，结合重复实验、配对检验、Bootstrap 区间和多重比较校正。样本量或量化精度消融如仅进行单次运行，应作为探索性证据报告。',
        '在评价维度方面，准确率和 Macro-F1 不能直接回答概率是否可信、哪些样本适合自动处理。置信度校准、选择性预测和保形预测分别对应不同的评价目标，内部交叉拟合结果不等同于部署校准，整体边际覆盖也不等同于每条预测的条件正确率。',
        '据此，本课题拟以 FinFE 中文金融社交媒体情感三分类数据为对象，在统一数据清洗与划分下比较 TF-IDF、中文 RoBERTa、大模型提示与 LoRA 微调，围绕三个问题开展研究：性能优势是否可信；置信度能够支持哪些决策；模型在哪里失效及结论能够外推到哪里。结合多随机种子、配对统计分析、可靠性评价与错误案例，形成可复核的证据，并明确单数据集、有限重复及缺少独立外部验证的限制。')
    add('refhead','参考文献')
    refs=[x for x in ps if re.match(r'^\[\d+\]',x)]
    assert len(refs)==36
    for s in refs:
        s=s.replace('部慧, 解峥, 李佳鸿, 吴俊杰.','部慧, 解峥, 李佳鸿, 等.')
        s=s.replace('石善冲, 朱颖楠, 赵志刚, 康凯立, 熊熊.','石善冲, 朱颖楠, 赵志刚, 等.')
        # Format online preprints as online resources; retain source authors, titles and IDs.
        s=re.sub(r'\[J\]\. arXiv preprint arXiv:([\d.]+), (\d{4})\.',
                 r'[EB/OL]. \2[2026-11-15]. https://arxiv.org/abs/\1.',s)
        add('ref',s)
    assert sum(len(re.findall(r'[\u4e00-\u9fff]',s)) for k,s in rows if k=='body')>2000
    return rows


def fill_review():
    with ZipFile(BASE) as z:
        root=etree.fromstring(z.read('word/document.xml'))
    body=root.find(q('body')); ps=body.findall(q('p'))
    tables=body.findall(q('tbl'))
    cover_value(tables[0].findall(q('tr'))[0].findall(q('tc'))[1],TITLE)
    cells=[tr.findall(q('tc')) for tr in tables[1].findall(q('tr'))]
    for (ri,ci),value in { (0,1):'数理学院',(0,3):'应用统计学',(1,1):'23统计2',(1,3):'23211040218',(2,1):'陈荣伟',(2,3):'钱乐旦'}.items():
        cover_value(cells[ri][ci],value)
    rewrite(ps[16],TITLE,'title'); rewrite(ps[17],'文献综述','subtitle')
    # Instruction slots remain as compact empty paragraphs, without hidden sample text.
    for p in ps[18:22]: rewrite(p,'','empty')
    items=content()
    # Use existing section anchors, preserving the original paragraph nodes and sequence.
    specs=[(22,26,'1 研究背景、研究意义'),(26,27,'2 国内外研究现状和分析'),
           (27,29,'2.1 国外研究现状'),(29,31,'2.2 国内研究现状'),
           (31,34,'3 研究的发展趋势和展望'),(34,47,'参考文献')]
    for start,end,anchor in reversed(specs):
        a=next(i for i,(k,t) in enumerate(items) if t==anchor)
        b=next((i for i in range(a+1,len(items)) if items[i][0] in {'h1','h2','refhead'}),len(items))
        section=items[a:b]; hosts=ps[start:end]
        for i,(kind,text) in enumerate(section):
            if i<len(hosts): p=hosts[i]
            else:
                p=etree.Element(q('p')); previous=hosts[-1] if i==len(hosts) else pnew
                body.insert(body.index(previous)+1,p)
            rewrite(p,text,kind)
            pnew=p
        for p in hosts[len(section):]: rewrite(p,'','empty')
    xml=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
    with ZipFile(BASE) as zin, ZipFile(OUT,'w') as zout:
        for info in zin.infolist():
            zout.writestr(info,xml if info.filename=='word/document.xml' else zin.read(info.filename))
    verify(items)
    print(OUT)
    return OUT


def verify(items):
    d=Document(OUT)
    assert len(d.tables)==2 and len(d.sections)==1
    alltext='\n'.join(p.text for p in d.paragraphs)+'\n'+'\n'.join(c.text for t in d.tables for r in t.rows for c in r.cells)
    for x in [TITLE,'陈荣伟','23211040218','钱乐旦']: assert x in alltext,x
    for x in ['张三三','李四四','21212345678','研究内容1','模板保留节点','四号黑体加粗','初中几何','一、引言']: assert x not in alltext,x
    actual=[p for p in d.paragraphs if p.text.strip()][-len(items):]
    assert [p.text for p in actual]==[t for k,t in items]
    refs=[]
    for p,(kind,text) in zip(actual,items):
        pp=p._p.find(q('pPr'))
        assert pp.find(q('spacing')).get(q('line'))=='300'
        assert pp.find(q('snapToGrid')).get(q('val'))=='0'
        ind=pp.find(q('ind'))
        assert ind.get(q('firstLineChars'))==('200' if kind=='body' else '0')
        for r in p.runs:
            assert r.font.color.rgb is not None and str(r.font.color.rgb)=='000000'
            if kind in {'body','ref'}:
                assert r.font.name=='Times New Roman' and r.font.size.pt==10.5
                assert r._r.find(q('rPr')).find(q('rFonts')).get(q('eastAsia'))=='宋体'
        if kind=='ref': refs.append(int(re.match(r'^\[(\d+)\]',text).group(1)))
    assert refs==list(range(1,37))
    titlep=next(p for p in d.paragraphs if p.text==TITLE)
    assert titlep.alignment==1 and titlep.runs[0].font.size.pt==18
    assert titlep._p.find(q('pPr')).find(q('pageBreakBefore')).get(q('val'))=='1'
    with ZipFile(BASE) as a,ZipFile(OUT) as b:
        changed=[n for n in a.namelist() if a.read(n)!=b.read(n)]
        assert changed==['word/document.xml'],changed
        ra=etree.fromstring(a.read('word/document.xml')); rb=etree.fromstring(b.read('word/document.xml'))
        for ta,tb in zip(ra.xpath('//w:tbl',namespaces=NS),rb.xpath('//w:tbl',namespaces=NS)):
            assert etree.tostring(ta.find(q('tblPr')))==etree.tostring(tb.find(q('tblPr')))
            assert etree.tostring(ta.find(q('tblGrid')))==etree.tostring(tb.find(q('tblGrid')))
        assert etree.tostring(ra.find('.//'+q('sectPr')))==etree.tostring(rb.find('.//'+q('sectPr')))
    QA.write_text('文献综述格式修订核验\n原模板：'+str(BASE)+'\n输出：'+str(OUT)+'\n正文题目：黑体18pt、小二、居中、另页开始；副标题黑体18pt居中\n封面题目：楷体_GB2312 14pt、居中；身份为陈荣伟/23211040218/钱乐旦\n章节：1 研究背景、研究意义；2 国内外研究现状和分析；2.1 国外研究现状；2.2 国内研究现状；3 研究的发展趋势和展望\n一级黑体14pt加粗、二级黑体12pt加粗；字面数字编号，无中文章编号或重复自动编号\n正文：宋体五号，英文数字Times New Roman，首行2字符，1.25倍，关闭网格吸附\n参考文献：36条，逐条成段，[1]至[36]，中文宋体/英文TNR五号，1.25倍，无首行缩进\n作者超过3人采用前三名加等/et al.；在线预印本使用[EB/OL]及原arXiv地址\n保持2原表格、原表格网格/属性/单元格合并、1分节；仅document.xml改变，其余原部件字节一致\n内容与段落格式检查通过；页面检查待完成。\n',encoding='utf-8')

if __name__=='__main__': fill_review()
