from pathlib import Path
import json,re,hashlib,subprocess
from docx import Document
from docx.oxml.ns import qn
import fitz
out=Path('outputs/analysis/extension')
md=Path('docs/mcp-thesis-draft.md').read_text(encoding='utf8')
text,bib=md.split('# 参考文献\n')
refs=re.findall(r'^\[(\d+)\] (.+)$',bib,re.M)
assert [int(i) for i,_ in refs]==list(range(1,34))
used=set()
for group in re.findall(r'\[([0-9]+(?:[,-][0-9]+)*)\]',text):
    for pair in group.split(','):
        a,*b=map(int,pair.split('-'));used.update(range(a,(b or [a])[0]+1))
assert used==set(range(1,34)),used
review=json.loads(Path('outputs/analysis/reference-audit-final.json').read_text(encoding='utf8'))['references']
links=[]
for (n,cite),rid in zip(refs,[2,1,29,30,3,8,11,12,32,4,5,14,33,6,7,15,18,19,34,9,21,25,28,26,10,13,22,23,24,27,None,None,None]):
    if rid:
        r=review[rid-1];assert r['id']==rid and r['status'] in ('confirmed','existence confirmed') or (rid==24 and r['status'].startswith('confirmed;'))
        norm=lambda x:re.sub(r'[^\w]','',x.lower())
        assert norm(r['title']) in norm(cite),(n,r['title'],cite)
        links.append(dict(id=n,citation=cite,review_id=rid,status=r['status'],doi=r.get('doi'),sources=r['source_urls'],limits=r.get('issues')))
    else:
        r=json.loads((out/f'reference{n}.json').read_text(encoding='utf8'))
        links.append(dict(id=n,citation=cite,record=r))
(out/'draft_references.json').write_text(json.dumps(links,ensure_ascii=False,indent=2),encoding='utf8')
path=next(Path('outputs/final').glob('论文初稿*.docx'))
d=Document(path);root=d._element
anchors={e.get(qn('w:name')) for e in root.xpath('.//w:bookmarkStart')}
links=[e.get(qn('w:anchor')) for e in root.xpath('.//w:hyperlink[@w:anchor]')]
assert set(links)<=anchors,set(links)-anchors
assert all('Ref'+str(n) in anchors for n,_ in refs)
assert len(root.xpath('.//m:oMath'))==17 and len(d.tables)==24 and len(d.sections)==4
assert not re.search('此处插入|待填|模板保留节点|张三三|李四四|TODO|21212345678|xxx',''.join(root.xpath('.//w:t/text()')),re.I)
assert all(f'[{n}] {cite}' in [p.text for p in d.paragraphs] for n,cite in refs)
cells=0
for block,t in zip(re.findall(r'(?:^\|.+\|\n)+',md,re.M),d.tables,strict=True):
    rows=block.splitlines();rows.pop(1)
    for i,line in enumerate(rows):
        for j,c in enumerate(line.strip('|').split('|')):
            a=c.strip().replace('**','').replace('`','');b=t.cell(i,j).text.strip()
            assert a==b,(cells,i,j,a,b)
            cells+=1
pdf=fitz.open(path.with_suffix('.pdf'))
assert all(len(p.get_text().strip())>100 and '错误!' not in p.get_text() for p in pdf)
assert '第1章' in pdf[6].get_text().replace(' ','') and '附录1' in pdf[-1].get_text().replace(' ','')
report=dict(references=len(refs),links=len(links),table_cells=cells,pages=len(pdf),equations=17,figures=len(root.xpath('.//w:drawing')),sections=len(d.sections),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [path,path.with_suffix('.pdf'),Path('docs/latex-preview/main.pdf')]})
print(report);(out/'checks.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
