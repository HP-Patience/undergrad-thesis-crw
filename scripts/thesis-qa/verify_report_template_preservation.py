from zipfile import ZipFile
from pathlib import Path
from docx import Document
TITLE='基于LoRA微调的大语言模型中文金融情感分类研究'
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'outputs/analysis/converted-report-templates'
FINAL=ROOT/'outputs/final'
pairs=[
 (BASE/'_开题模板源副本.docx',FINAL/f'开题报告_模板就地填充_{TITLE}.docx','开题报告'),
 (BASE/'_综述模板源副本.docx',FINAL/f'文献综述_模板就地填充_{TITLE}.docx','文献综述'),
]
for base,out,label in pairs:
 with ZipFile(base) as a,ZipFile(out) as b:
  changed=[n for n in a.namelist() if n in b.namelist() and a.read(n)!=b.read(n)]
  missing=[n for n in a.namelist() if n not in b.namelist()]
  unchanged=[n for n in a.namelist() if n in b.namelist() and a.read(n)==b.read(n)]
  hdr=[n for n in a.namelist() if n.startswith('word/header') and n.endswith('.xml')]
  ftr=[n for n in a.namelist() if n.startswith('word/footer') and n.endswith('.xml')]
  media=[n for n in a.namelist() if n.startswith('word/media/') and not n.endswith('/')]
  print(label)
  print('baseline_parts',len(a.namelist()),'unchanged',len(unchanged),'changed',changed,'missing',missing)
  print('headers_preserved',all(a.read(n)==b.read(n) for n in hdr),len(hdr),'footers_preserved',all(a.read(n)==b.read(n) for n in ftr),len(ftr))
  print('styles_preserved',a.read('word/styles.xml')==b.read('word/styles.xml'),'numbering_preserved',a.read('word/numbering.xml')==b.read('word/numbering.xml'),'media_preserved',all(a.read(n)==b.read(n) for n in media))
 d=Document(out); print('paragraphs',len(d.paragraphs),'tables',len(d.tables),'sections',len(d.sections))
 print()
