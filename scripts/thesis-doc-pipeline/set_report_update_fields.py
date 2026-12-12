from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree
ROOT=Path(__file__).resolve().parents[2]; FINAL=ROOT/'outputs/final'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'; Q='{%s}updateFields'%W
for p in FINAL.glob('*模板就地填充*.docx'):
 tmp=p.with_suffix('.fields.docx')
 with ZipFile(p) as z, ZipFile(tmp,'w',ZIP_DEFLATED) as out:
  for info in z.infolist():
   data=z.read(info.filename)
   if info.filename=='word/settings.xml':
    root=etree.fromstring(data)
    node=root.find(Q)
    if node is None: node=etree.SubElement(root,Q)
    node.set(Q.replace('updateFields','val'),'true')
    data=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
   out.writestr(info,data)
 tmp.replace(p); print(p)
