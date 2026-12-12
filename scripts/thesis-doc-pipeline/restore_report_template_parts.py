from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'outputs'/'analysis'/'converted-report-templates'
FINAL=ROOT/'outputs'/'final'
TITLE='基于LoRA微调的大语言模型中文金融情感分类研究'
pairs=[('_开题模板源副本.docx',f'开题报告_模板就地填充_{TITLE}.docx'),('_综述模板源副本.docx',f'文献综述_模板就地填充_{TITLE}.docx')]
# Only these parts are intentionally edited by the fill step.
changed={'word/document.xml','word/_rels/document.xml.rels','word/settings.xml'}
for base_name,out_name in pairs:
    base=BASE/base_name; out=FINAL/out_name; tmp=out.with_suffix('.restored.docx')
    with ZipFile(base) as b, ZipFile(out) as o, ZipFile(tmp,'w',ZIP_DEFLATED) as w:
        for info in b.infolist():
            name=info.filename
            data=o.read(name) if name in changed else b.read(name)
            w.writestr(info,data)
        # Retain only baseline parts plus the intentionally changed parts.
    tmp.replace(out)
    print(out)
