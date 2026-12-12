from zipfile import ZipFile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
p=ROOT/'outputs/final/论文初稿_模板就地填充_基于LoRA微调的大语言模型中文金融情感分类研究.docx'
with ZipFile(p) as z:
 for needle in ['张三三','21212345678','李四四','xxx']:
  hits=[]
  for n in z.namelist():
   try:
    if needle.encode() in z.read(n): hits.append(n)
   except Exception: pass
  print(needle,hits)
