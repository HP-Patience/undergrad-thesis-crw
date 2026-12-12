"""Refresh the populated school template from the generated draft; Windows + Word."""
import io, re, json, subprocess, copy
from pathlib import Path
from docx import Document
from docx.oxml import OxmlElement as E
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.enum.section import WD_SECTION
import win32com.client as com

src=Document('docs/thesis-draft.docx')
path=next(Path('outputs/final').glob('论文初稿*.docx'))
d=Document(io.BytesIO(subprocess.check_output(['git','show','51063b2:'+path.as_posix()])))
pp=d.paragraphs
body=d._element.body
for elem in list(body)[list(body).index(pp[62]._p)+1:]:
    if elem.tag!=qn('w:sectPr'):body.remove(elem)
for p in pp[:62]:
    if '模板保留节点' in p.text:p.clear()
for i,text in {20:'完成日期：        年    月    日',33:'',38:'年    月    日',43:src.paragraphs[1].text,45:src.paragraphs[2].text,56:src.paragraphs[4].text,58:src.paragraphs[5].text}.items():
    p=pp[i];p.clear();r=p.add_run(text);r.font.name='Times New Roman';r.font.size=Pt(10.5 if i>40 else 14);r._r.rPr.rFonts.set(qn('w:eastAsia'),'宋体')
    p.paragraph_format.line_spacing=1.25
for i in [24,25,27,31,32,33,35,37,44,46,47,48,49,50,52,53,54,57,59,60]:
    p=pp[i]
    if not p.text.strip():p._p.getparent().remove(p._p)
pp[51].paragraph_format.page_break_before=True
pp[51].paragraph_format.space_after=Pt(18)
pp[11].clear()
r=pp[11].add_run('题  目：  基于LoRA微调的大语言模型中文金融情感分类研究');r.font.size=Pt(14);r.bold=True;r.underline=True
pp[11].paragraph_format.left_indent=Pt(0);pp[11].paragraph_format.first_line_indent=Pt(0);pp[11].alignment=1
pp[62].style='Normal'
toc=d.add_paragraph();toc.add_run('目录')
d.add_section(WD_SECTION.NEW_PAGE)
for s in d.sections[2:]:
    s.header.is_linked_to_previous=False;s.footer.is_linked_to_previous=False
    h=s.header.paragraphs[0];h.text='温州大学数理学院本科毕业论文';h.alignment=1
    f=s.footer.paragraphs[0];f.clear();f.alignment=1;field=E('w:fldSimple');field.set(qn('w:instr'),'PAGE');f._p.append(field)
    s.left_margin=d.sections[1].left_margin;s.right_margin=d.sections[1].right_margin
    num=E('w:pgNumType');num.set(qn('w:start'),'1');num.set(qn('w:fmt'),'upperRoman' if s._sectPr is d.sections[2]._sectPr else 'decimal');s._sectPr.append(num)
for k,size in [(1,15),(2,14),(3,12)]:
    style=d.styles[f'Heading {k}'];style.font.size=Pt(size);style.font.name='Times New Roman';style.element.rPr.rFonts.set(qn('w:eastAsia'),'黑体')
start=src.paragraphs[6]._p
for elem in list(src._element.body)[list(src._element.body).index(start):-1]:
    el=copy.deepcopy(elem)
    for st in el.iter(qn('w:pStyle')):
        val=st.get(qn('w:val'))
        if val.startswith('Heading'):st.set(qn('w:val'),d.styles['Heading '+val[-1]].style_id)
    for blip in el.iter(qn('a:blip')):
        old=blip.get(qn('r:embed'));rid,_=d.part.get_or_add_image(io.BytesIO(src.part.related_parts[old].blob));blip.set(qn('r:embed'),rid)
    body.insert(-1,el)
chap=next(p for p in d.paragraphs if p.text.startswith('第1章'))
chap.paragraph_format.page_break_before=False
# Keep the six short examples together with the explanatory note.
for table in d.tables:
    if table.cell(0, 0).text == '行号' and table.cell(0, 2).text == '原始文本':
        for row in table.rows[:-1]:
            for cell in row.cells:
                cell.paragraphs[-1].paragraph_format.keep_with_next = True
ref=False
for p in d.paragraphs+ [p for t in d.tables for row in t.rows for c in row.cells for p in c.paragraphs]:
    if p.text=='参考文献':ref=True
    if p.text=='致谢':ref=False
    if ref:
        m=re.match(r'^\[(\d+)\]',p.text)
        if m:
            b=E('w:bookmarkStart');b.set(qn('w:id'),str(800+int(m[1])));b.set(qn('w:name'),'Ref'+m[1]);p._p.insert(1,b)
            end=E('w:bookmarkEnd');end.set(qn('w:id'),b.get(qn('w:id')));p._p.append(end)
        continue
    for r in p.runs:
        if not re.search(r'\[\d+(?:[,-]\d+)*\]',r.text):continue
        for part in re.split(r'(\[\d+(?:[,-]\d+)*\])',r.text):
            if not part:continue
            new=copy.deepcopy(r._r);new.text=part
            if part.startswith('[') and re.fullmatch(r'\[\d+(?:[,-]\d+)*\]',part):
                link=E('w:hyperlink');link.set(qn('w:anchor'),'Ref'+re.search(r'\d+',part)[0]);link.append(new);r._r.addprevious(link)
            else:r._r.addprevious(new)
        p._p.remove(r._r)
d.save(path)
app=com.DispatchEx('Word.Application');app.Visible=False;app.DisplayAlerts=0
try:
    doc=app.Documents.Open(str(path.resolve()),AddToRecentFiles=False)
    assert doc.OMaths.Count==17
    eq=[]
    for j in range(1,18):
        m=doc.OMaths(j);m.BuildUp();eq.append(dict(number=j,text=m.Range.Text,functions=m.Functions.Count))
    target=doc.Paragraphs(toc._p.getparent().index(toc._p)+1).Range
    assert target.Text.strip()=='目录',repr(target.Text)
    target.End-=1
    table=doc.TablesOfContents.Add(target,True,1,3,UseHyperlinks=True)
    doc.Repaginate();table.Update();table.Range.ParagraphFormat.SpaceAfter=0;table.Range.ParagraphFormat.SpaceBefore=0;table.Range.ParagraphFormat.LineSpacingRule=4;table.Range.ParagraphFormat.LineSpacing=14;doc.Repaginate();table.UpdatePageNumbers()
    doc.Save();doc.ExportAsFixedFormat(str(path.with_suffix('.pdf').resolve()),17)
    report=dict(word=app.Version,pages=doc.ComputeStatistics(2),toc=table.Range.Paragraphs.Count,sections=doc.Sections.Count,formulas=eq)
    print({k:v for k,v in report.items() if k!='formulas'})
    Path('outputs/analysis/extension/word.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    doc.Close(False)
finally:app.Quit(0)
