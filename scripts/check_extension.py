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
assert len(root.xpath('.//m:oMath'))==17 and len(d.tables)==28 and len(d.sections)==4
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

# Check the actual model keys, row order and rounding against saved statistics.
import csv

def rows_for(number):
    block = re.search(r'^> 表 4-' + str(number) + r' [^\n]+\n\n((?:\|.+\|\n)+)',md,re.M)[1]
    return [[c.strip().replace('**','') for c in line.strip('|').split('|')]
            for line in block.splitlines()[2:]]

with (out.parent/'main_results.csv').open(encoding='utf-8-sig',newline='') as f:
    main = {r['模型']:r for r in csv.DictReader(f)}
for number in (1,2):
    seen=set()
    for name,*values in rows_for(number):
        key=name.replace(' + LoRA',' LoRA').replace(' + ','+').replace('逻辑回归','LR').replace('（每类 3 例）','(3)')
        r=main[key];seen.add(key)
        def fmt(k):return format(float(r[k]),'.3f')
        def pair(k):return fmt(k+'均值') + (' ± '+fmt(k+'标准差') if r['运行次数']=='3' else '')
        if number==1:
            expected=[r['运行次数'],pair('准确率'),pair('MacroF1'),f"[{fmt('MacroF1_CI下限')}, {fmt('MacroF1_CI上限')}]"]
        else:expected=[fmt(k+'F1') for k in ('消极','中性','积极')]
        assert values==expected,(number,key,values,expected)
    assert seen==set(main) and len(rows_for(number))==len(main)
paired=json.loads((out/'paired_errors.json').read_text(encoding='utf8'))
for name,digest in paired['input_sha256'].items():
    assert hashlib.sha256((Path('outputs/predictions')/name).read_bytes()).hexdigest()==digest
for record,row in zip(paired['rows'],rows_for(17),strict=True):
    lo,hi=record['wilson95']
    assert row==[record['label'],str(record['n']),str(record['errors']),f"{record['rate']:.2%}",f'{lo:.2%} 至 {hi:.2%}']
columns=['both_right','qwen_only','roberta_only','both_wrong','net_gain']
expected=[]
for record in paired['rows']:
    assert sum(record[k] for k in columns[:4])==record['n']
    assert record['roberta_only']+record['both_wrong']==record['errors']
    assert record['net_gain']==record['qwen_only']-record['roberta_only']
    expected.append([record['label'],*(str(record[k]) for k in columns)])
expected.append(['合计',*(str(sum(row[k] for row in paired['rows'])) for k in columns)])
assert rows_for(18)==expected
with (out.parent/'mcnemar.csv').open(encoding='utf-8-sig', newline='') as f:
    comparison,=[row for row in csv.reader(f) if row[:2]==['RoBERTa','Qwen3-8B LoRA']]
assert expected[-1][2:4]==comparison[2:4][::-1]
assert f"χ²({paired['df']}) = {paired['chi2']:.3f}" in text and f"Cramér V 为 {paired['V']:.3f}" in text
assert not any(phrase in md for phrase in ['双人编码','两位标注者','coding_counts.json','词面特征的探索性检验','五类主要特征'])
curve=json.loads((out.parent/'sample_size_repeated.json').read_text())
assert not curve['missing'] and len(curve['summary'])==14
for i,(row,n) in enumerate(zip(rows_for(20),curve['sizes'],strict=True)):
    expected=[str(n)]
    for model in ['bert-base-chinese','Qwen3-8B_lora_r16']:
        r,=[r for r in curve['summary'] if r['n']==n and r['model']==model]
        assert r['count']==3
        expected.append(f"{r['mean']:.4f} ± {r['std']:.4f}")
    expected.extend([f"{curve['difference'][i]:.4f}",f"{curve['lower'][i]:.4f} 至 {curve['upper'][i]:.4f}",f"{curve['holm'][i]:.4f}"])
    assert row==expected,(n,row,expected)
for row,m in zip(rows_for(21),json.loads((out/'scale.json').read_text(encoding='utf8')),strict=True):
    assert m==json.loads(Path('outputs/metrics',m['model']+'.json').read_text(encoding='utf8'))
    assert row==[m['base_model'].split('-')[1],str(m['trainable_params']),f"{m['macro_f1']:.4f}",f"{m['accuracy']:.4f}",f"{m['peak_gpu_gb_total']:.2f}",f"{m['seconds']:.1f}"]
assert len(root.xpath('.//w:drawing'))==10
report['source_checked_rows']={str(i):len(rows_for(i)) for i in (1,2,17,18,20,21)}
print(report)
(out/'checks.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
