from zipfile import ZipFile
from pathlib import Path
import hashlib
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS={'w':W}
ROOT=Path(__file__).resolve().parents[2]
t=ROOT/'template/数理学院本科毕业设计（论文）正文模板20260929.docx'
o=ROOT/'outputs/final/论文初稿_模板就地填充_基于LoRA微调的大语言模型中文金融情感分类研究.docx'
with ZipFile(t) as a, ZipFile(o) as b:
 changed=[]; missing=[]; unchanged=[]
 for n in a.namelist():
  if n not in b.namelist(): missing.append(n)
  elif a.read(n)==b.read(n): unchanged.append(n)
  else: changed.append(n)
 print('changed_existing=',changed)
 print('missing=',missing)
 print('unchanged=',len(unchanged),'/',len(a.namelist()))
 for prefix in ['word/header','word/footer']:
  names=[n for n in a.namelist() if n.startswith(prefix) and n.endswith('.xml')]
  print(prefix,'preserved=',all(a.read(n)==b.read(n) for n in names),'count=',len(names))
 print('styles_preserved=',a.read('word/styles.xml')==b.read('word/styles.xml'))
 print('numbering_preserved=',a.read('word/numbering.xml')==b.read('word/numbering.xml'))
 orig=etree.fromstring(a.read('word/document.xml')); out=etree.fromstring(b.read('word/document.xml'))
 print('sections=',len(orig.xpath('.//w:pPr/w:sectPr',namespaces=NS)),len(out.xpath('.//w:pPr/w:sectPr',namespaces=NS)))
 print('orig_media_preserved=',all(a.read(n)==b.read(n) for n in a.namelist() if n.startswith('word/media/') and not n.endswith('/')))
 print('output_sha256=',hashlib.sha256(o.read_bytes()).hexdigest())
