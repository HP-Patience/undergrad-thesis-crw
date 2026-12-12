from __future__ import annotations
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile
from lxml import etree
import re
from docx import Document

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'outputs'/'analysis'/'converted-report-templates'
FINAL=ROOT/'outputs'/'final'
TITLE='基于LoRA微调的大语言模型中文金融情感分类研究'
STUDENT='陈荣伟'; STUDENT_ID='23211040218'; CLASS='23统计2'; ADVISOR='钱乐旦'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'; NS={'w':W}

def q(local): return '{%s}%s'%(W,local)
def visible(p): return ''.join(x.text or '' for x in p.iter(q('t'))).strip()

def clone_ppr(sample_p):
    ppr=sample_p.find(q('pPr'))
    return deepcopy(ppr) if ppr is not None else etree.Element(q('pPr'))

def clone_rpr(sample_p):
    r=sample_p.find(q('r'))
    rpr=r.find(q('rPr')) if r is not None else None
    return deepcopy(rpr) if rpr is not None else None

def clear_p(p):
    ppr=p.find(q('pPr'))
    for ch in list(p):
        if ch is not ppr: p.remove(ch)

def set_p_text(p,text,sample_p=None):
    old_ppr=p.find(q('pPr'))
    new_ppr=clone_ppr(sample_p) if sample_p is not None else None
    if old_ppr is not None: p.remove(old_ppr)
    if new_ppr is not None: p.insert(0,new_ppr)
    clear_p(p)
    r=etree.SubElement(p,q('r'))
    if sample_p is not None:
        rpr=clone_rpr(sample_p)
        if rpr is not None: r.append(rpr)
    t=etree.SubElement(r,q('t')); t.text=text
    if text[:1].isspace() or text[-1:].isspace(): t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')

def set_cell_text(cell,text):
    p=cell._tc.find(q('p'))
    if p is None: p=etree.SubElement(cell._tc,q('p'))
    for ch in list(cell._tc):
        if ch.tag==q('p') and ch is not p: cell._tc.remove(ch)
    set_p_text(p,text,p)

def new_para_from_source(text, sample_p, source_p=None, ref=False):
    p=etree.Element(q('p')); p.append(clone_ppr(sample_p))
    if ref:
        ps=p.find(q('pPr')).find(q('pStyle'))
        if ps is None: ps=etree.SubElement(p.find(q('pPr')),q('pStyle'))
        ps.set(q('val'),'参考文献列表')
    if source_p is not None:
        for ch in source_p:
            if ch.tag!=q('pPr'): p.append(deepcopy(ch))
    else:
        r=etree.SubElement(p,q('r')); rpr=clone_rpr(sample_p)
        if rpr is not None: r.append(rpr)
        t=etree.SubElement(r,q('t')); t.text=text
        if text[:1].isspace() or text[-1:].isspace(): t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
    return p

def strip_ref_prefix(p):
    for t in p.iter(q('t')):
        if t.text and t.text.strip():
            t.text=re.sub(r'^\s*\[\d+\]\s*','',t.text, count=1)
            break

def cell_line_kind(text,first=False):
    if first: return 'heading'
    if text.startswith('['): return 'ref'
    if text.startswith('（') or text.startswith('研究问题') or text.startswith('统计方法') or text.startswith('学院时间'): return 'sub'
    return 'body'

def set_cell_lines(cell,items,samples):
    tc=cell._tc; tcpr=tc.find(q('tcPr'))
    for ch in list(tc):
        if ch is not tcpr: tc.remove(ch)
    for idx,item in enumerate(items):
        text=item[0] if isinstance(item,tuple) else item
        kind=item[1] if isinstance(item,tuple) and len(item)>1 else cell_line_kind(text,idx==0)
        p=etree.SubElement(tc,q('p'))
        p.append(clone_ppr(samples[kind]))
        if kind=='ref':
            ppr=p.find(q('pPr'))
            for tag in ('pStyle','numPr'):
                node=ppr.find(q(tag)) if ppr is not None else None
                if node is not None: ppr.remove(node)
        r=etree.SubElement(p,q('r')); rpr=clone_rpr(samples[kind])
        if rpr is not None: r.append(rpr)
        t=etree.SubElement(r,q('t')); t.text=text
        if text[:1].isspace() or text[-1:].isspace(): t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')

def section_start(ps,prefix): return next(i for i,x in enumerate(ps) if x.startswith(prefix))

def fill_proposal():
    from fill_proposal_hierarchy import fill_proposal as fill_hierarchical_proposal
    return fill_hierarchical_proposal()

def review_kind(text):
    if text.startswith('['): return 'ref'
    if text in {'摘要','参考文献'} or (len(text)>=2 and text[0] in '一二三四五六七八九十' and text[1] in '、.'):
        return 'heading'
    if text.startswith('（') and len(text)<30: return 'sub'
    return 'body'

def fill_review():
    from fill_review_format import fill_review as fill_formatted_review
    return fill_formatted_review()

if __name__=='__main__':
    print(fill_proposal()); print(fill_review())
