from docx import Document
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
files=list((ROOT/'outputs/final').glob('*.docx'))
checks=['基于LoRA微调的大语言模型中文金融情感分类研究','陈荣伟','23211040218','钱乐旦','第1章 绪论','参考文献']
for f in files:
    d=Document(f)
    txt='\n'.join(p.text for p in d.paragraphs)+'\n'+'\n'.join(c.text for t in d.tables for row in t.rows for c in row.cells)
    print(f.name, 'paragraphs=',len(d.paragraphs),'tables=',len(d.tables),'sections=',len(d.sections))
    for c in checks:
        print(' ',c, 'OK' if c in txt else 'MISSING')
    print(' headings=',sum(1 for p in d.paragraphs if p.style.name.startswith('Heading')))
