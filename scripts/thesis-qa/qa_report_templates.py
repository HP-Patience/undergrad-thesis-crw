from docx import Document
from pathlib import Path
TITLE='基于LoRA微调的大语言模型中文金融情感分类研究'
ROOT=Path(__file__).resolve().parents[2]
files=[ROOT/'outputs/final'/f'开题报告_模板就地填充_{TITLE}.docx',ROOT/'outputs/final'/f'文献综述_模板就地填充_{TITLE}.docx']
for f in files:
 d=Document(f); txt='\n'.join(p.text for p in d.paragraphs)+'\n'+'\n'.join(c.text for t in d.tables for row in t.rows for c in row.cells)
 print(f.name)
 print('paragraphs',len(d.paragraphs),'tables',len(d.tables),'sections',len(d.sections),'chars',len(txt))
 for x in [TITLE,'陈荣伟','23211040218','钱乐旦','参考文献','RQ1','RQ2','RQ3','张三三','21212345678','李四四']:
  print(x, 'OK' if x in txt else 'MISSING')
 print('oldRQ4=', 'RQ4' in txt)
