"""Link review citations to local bibliography bookmarks without recreating the DOCX."""
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile
import re
import json
from lxml import etree
from docx import Document

ROOT=Path(__file__).resolve().parents[2]
TITLE='基于LoRA微调的大语言模型中文金融情感分类研究'
SOURCE=ROOT/'outputs/final'/f'文献综述_引用角标修订版_{TITLE}.docx'
OUT=ROOT/'outputs/final'/f'文献综述_角标可跳转版_{TITLE}.docx'
QA=ROOT/'outputs/analysis/文献综述_角标跳转核验.json'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS={'w':W}
def q(x): return '{'+W+'}'+x
def text(p): return ''.join(p.xpath('.//w:t/text()',namespaces=NS))
def bookmark(n): return f'ReviewRef_{n:03d}'

def parse_marker(value):
    assert re.fullmatch(r'\[\d+(?:[-,]\d+)*\]',value), value
    numbers=[]
    for part in value[1:-1].split(','):
        if '-' in part:
            a,b=map(int,part.split('-'))
            numbers.extend(range(a,b+1))
        else: numbers.append(int(part))
    return numbers

def make_run(source,value):
    r=deepcopy(source)
    for e in list(r):
        if e.tag!=q('rPr'): r.remove(e)
    rp=r.find(q('rPr'))
    # Explicitly retain the approved black, un-underlined superscript appearance.
    for name,val in [('color','000000'),('u','none')]:
        el=rp.find(q(name))
        if el is None: el=etree.SubElement(rp,q(name))
        el.set(q('val'),val)
    t=etree.SubElement(r,q('t'))
    t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
    t.text=value
    return r

def main():
    with ZipFile(SOURCE) as z: root=etree.fromstring(z.read('word/document.xml'))
    body=root.find(q('body'))
    paragraphs=body.findall(q('p'))
    before=[text(p) for p in paragraphs]
    old_props=[etree.tostring(p.find(q('pPr'))) for p in paragraphs]
    refs={}
    for p in paragraphs:
        m=re.match(r'^\[(\d+)\] ',text(p))
        if m: refs[int(m.group(1))]=p
    assert set(refs)==set(range(1,38))
    existing_names=set(root.xpath('//w:bookmarkStart/@w:name',namespaces=NS))
    next_id=max([int(v) for v in root.xpath('//w:bookmarkStart/@w:id',namespaces=NS)]+[-1])+1
    for n,p in refs.items():
        assert bookmark(n) not in existing_names
        start=etree.Element(q('bookmarkStart'))
        start.set(q('id'),str(next_id)); start.set(q('name'),bookmark(n))
        end=etree.Element(q('bookmarkEnd')); end.set(q('id'),str(next_id))
        pos=1 if p.find(q('pPr')) is not None else 0
        p.insert(pos,start); p.append(end)
        next_id+=1
    citations=[r for r in root.xpath('//w:r',namespaces=NS)
               if r.xpath('./w:rPr/w:vertAlign/@w:val',namespaces=NS)==['superscript']]
    assert len(citations)==53
    links=[]
    expected={}
    for r in citations:
        p=r.getparent(); value=text(r); nums=parse_marker(value)
        assert all(n in refs for n in nums)
        pos=p.index(r)
        p.remove(r)
        for i,n in enumerate(nums):
            if i:
                p.insert(pos,make_run(r,',')); pos+=1
            link=etree.Element(q('hyperlink'))
            link.set(q('anchor'),bookmark(n))
            link.set(q('history'),'1')
            link.set(q('tooltip'),f'跳转到参考文献 [{n}]')
            label=('[' if i==0 else '')+str(n)+(']' if i==len(nums)-1 else '')
            link.append(make_run(r,label))
            p.insert(pos,link); pos+=1
            links.append({'paragraph':paragraphs.index(p),'number':n,'anchor':bookmark(n)})
        expected[paragraphs.index(p)]=text(p)
    xml=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
    with ZipFile(SOURCE) as zin, ZipFile(OUT,'w') as zout:
        for info in zin.infolist():
            zout.writestr(info,xml if info.filename=='word/document.xml' else zin.read(info.filename))
    # Reopen with python-docx, and use XML for hyperlinks (not exposed in older runs APIs).
    doc=Document(OUT)
    assert len(doc.tables)==2 and len(doc.sections)==1
    with ZipFile(OUT) as z: checked=etree.fromstring(z.read('word/document.xml'))
    after=checked.find(q('body')).findall(q('p'))
    assert len(after)==len(paragraphs)
    for i,p in enumerate(after):
        assert text(p)==expected.get(i,before[i]),i
        assert etree.tostring(p.find(q('pPr')))==old_props[i],i
    actual_links=checked.xpath('//w:hyperlink',namespaces=NS)
    assert len(actual_links)==len(links)
    targets={b.get(q('name')): b for b in checked.xpath('//w:bookmarkStart',namespaces=NS)}
    for link,row in zip(actual_links,links):
        anchor=link.get(q('anchor'))
        assert anchor==row['anchor'] and anchor in targets
        assert text(targets[anchor].getparent()).startswith(f'[{row["number"]}] ')
        assert link.xpath('./w:r/w:rPr/w:vertAlign/@w:val',namespaces=NS)==['superscript']
    assert {row['number'] for row in links}==set(range(1,38))
    assert len(targets)==37
    with ZipFile(SOURCE) as a,ZipFile(OUT) as b:
        assert [n for n in a.namelist() if a.read(n)!=b.read(n)]==['word/document.xml']
    QA.write_text(json.dumps({'output':str(OUT),'citation_groups':53,
                              'hyperlinks':len(links),'bookmarks':37,
                              'range_policy':'组合引用展开为单个序号，每个序号跳转至各自文末条目',
                              'checks':'all anchors resolve to matching references; true superscript; paragraph formatting preserved; only document.xml changed',
                              'links':links},ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'{OUT}\n53 citation groups; {len(links)} internal hyperlinks; 37 bookmarks. All checks passed.')
    return OUT

if __name__=='__main__': main()
