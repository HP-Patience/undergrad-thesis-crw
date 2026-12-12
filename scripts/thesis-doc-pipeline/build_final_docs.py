from docx import Document
from docx.shared import Inches, Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE
from pathlib import Path
import copy, re

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'outputs' / 'final'
OUT.mkdir(parents=True, exist_ok=True)
TITLE = '基于LoRA微调的大语言模型中文金融情感分类研究'
EN_TITLE = 'Chinese Financial Sentiment Classification with LoRA-Fine-Tuned Large Language Models'
PYTHON_PLACEHOLDER='（待填写）'
STUDENT='陈荣伟'
STUDENT_ID='23211040218'
CLASS_NAME='23统计2'
ADVISOR='钱乐旦'
SCHOOL='温州大学'

# ---------- document styles ----------
def set_run_font(run, east='宋体', latin='Times New Roman', size=10.5, bold=None, italic=None):
    run.font.name = latin
    run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), east)
    run.font.size = Pt(size)
    if bold is not None: run.bold = bold
    if italic is not None: run.italic = italic

def set_style_font(style, east='宋体', latin='Times New Roman', size=10.5, bold=False):
    style.font.name = latin
    style._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), east)
    style.font.size = Pt(size)
    style.font.bold = bold

def setup_doc(doc):
    sec = doc.sections[0]
    sec.top_margin = Cm(2.5); sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(2.8); sec.right_margin = Cm(2.5)
    sec.header_distance = Cm(1.5); sec.footer_distance = Cm(1.5)
    settings = doc.settings.element
    update = settings.find(qn('w:updateFields'))
    if update is None:
        update = OxmlElement('w:updateFields')
        settings.append(update)
    update.set(qn('w:val'), 'true')
    styles = doc.styles
    normal = styles['Normal']
    set_style_font(normal, size=10.5)
    normal.paragraph_format.line_spacing = 1.25
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.first_line_indent = Cm(0.74)
    for name, size in [('Heading 1',15), ('Heading 2',14), ('Heading 3',12)]:
        s=styles[name]; set_style_font(s, east='黑体', size=size, bold=True)
        s.paragraph_format.line_spacing=1.25
        s.paragraph_format.space_before=Pt(8 if name!='Heading 3' else 4)
        s.paragraph_format.space_after=Pt(4)
        s.paragraph_format.keep_with_next=True
        s.paragraph_format.first_line_indent=Cm(0)
    if 'Title' in styles:
        s=styles['Title']; set_style_font(s,east='黑体',size=18,bold=True)
        s.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
        s.paragraph_format.space_after=Pt(18)
    if 'Caption' in styles:
        s=styles['Caption']; set_style_font(s,size=10.5)
        s.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
        s.paragraph_format.first_line_indent=Cm(0)
    if '参考文献列表' in styles:
        s=styles['参考文献列表']; set_style_font(s,size=10.5)
        s.paragraph_format.left_indent=Cm(0.74); s.paragraph_format.first_line_indent=Cm(-0.74)
        s.paragraph_format.line_spacing=1.0
    else:
        s=styles.add_style('参考文献列表', WD_STYLE_TYPE.PARAGRAPH)
        set_style_font(s,size=10.5)
        s.paragraph_format.left_indent=Cm(0.74); s.paragraph_format.first_line_indent=Cm(-0.74)
        s.paragraph_format.line_spacing=1.0
    return doc

def add_page_number(paragraph):
    paragraph.alignment=WD_ALIGN_PARAGRAPH.CENTER
    run=paragraph.add_run()
    fldChar1=OxmlElement('w:fldChar'); fldChar1.set(qn('w:fldCharType'),'begin')
    instr=OxmlElement('w:instrText'); instr.set(qn('xml:space'),'preserve'); instr.text=' PAGE '
    fldChar2=OxmlElement('w:fldChar'); fldChar2.set(qn('w:fldCharType'),'end')
    run._r.append(fldChar1); run._r.append(instr); run._r.append(fldChar2)
    set_run_font(run,size=9)

def add_field(paragraph, instr_text):
    run=paragraph.add_run()
    begin=OxmlElement('w:fldChar'); begin.set(qn('w:fldCharType'),'begin')
    instr=OxmlElement('w:instrText'); instr.set(qn('xml:space'),'preserve'); instr.text=instr_text
    separate=OxmlElement('w:fldChar'); separate.set(qn('w:fldCharType'),'separate')
    text=OxmlElement('w:t'); text.text='（打开文档后右键更新目录）'
    end=OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'),'end')
    run._r.extend([begin,instr,separate,text,end])

def add_header_footer(doc, header_text='数理学院本科毕业设计（论文）'):
    for sec in doc.sections:
        hp=sec.header.paragraphs[0]; hp.text=header_text; hp.alignment=WD_ALIGN_PARAGRAPH.CENTER
        for r in hp.runs: set_run_font(r,size=9,east='宋体')
        fp=sec.footer.paragraphs[0]; add_page_number(fp)

def add_center(doc, text='', size=10.5, bold=False, font='宋体', space_after=0):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after=Pt(space_after); p.paragraph_format.first_line_indent=Cm(0)
    r=p.add_run(text); set_run_font(r,east=font, size=size, bold=bold)
    return p

def add_body(doc, text, bold=False):
    p=doc.add_paragraph(style='Normal')
    p.paragraph_format.first_line_indent=Cm(0.74)
    r=p.add_run(text); set_run_font(r,bold=bold)
    return p

def add_heading(doc, text, level=1):
    p=doc.add_paragraph(style=f'Heading {level}')
    p.paragraph_format.first_line_indent=Cm(0)
    r=p.add_run(text); set_run_font(r,east='黑体',size={1:15,2:14,3:12}[level],bold=True)
    return p

def add_table(doc, rows, widths=None, font_size=9.5):
    if not rows: return None
    cols=max(len(r) for r in rows)
    t=doc.add_table(rows=len(rows), cols=cols)
    t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Table Grid'; t.autofit=True
    for i,row in enumerate(rows):
        # if note row is repeated in every cell, merge it to preserve readability
        vals=list(row)+['']*(cols-len(row))
        if i>0 and len(vals)>1 and len(set(vals))==1 and len(vals[0])>55:
            vals=[vals[0]]+['']*(cols-1)
            for j in range(1,cols):
                try: t.cell(i,0).merge(t.cell(i,j))
                except Exception: pass
        for j,val in enumerate(vals):
            c=t.cell(i,j); c.text=str(val); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in c.paragraphs:
                p.alignment=WD_ALIGN_PARAGRAPH.CENTER if i==0 else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.first_line_indent=Cm(0); p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.0
                for r in p.runs: set_run_font(r,size=font_size,bold=(i==0))
    return t

def iter_blocks(doc):
    from docx.table import Table, _Cell
    from docx.text.paragraph import Paragraph
    parent=doc.element.body
    for child in parent.iterchildren():
        if child.tag==qn('w:p'): yield Paragraph(child,parent)
        elif child.tag==qn('w:tbl'): yield Table(child,parent)

def copy_source_blocks(src, dst, transform=None, skip_table=None, insert_toc_before=None):
    """Copy blocks from source, retaining paragraph/table order and using plain text."""
    inserted=False
    for block in iter_blocks(src):
        from docx.table import Table
        if isinstance(block, Table):
            rows=[[c.text for c in row.cells] for row in block.rows]
            if skip_table and skip_table(rows): continue
            add_table(dst, rows)
            continue
        text=block.text
        if transform: text=transform(text)
        if text is None: continue
        if insert_toc_before and not inserted and text.strip()==insert_toc_before:
            add_toc(dst)
            inserted=True
        if not text.strip():
            dst.add_paragraph('')
            continue
        # Source paragraphs created from the XML body may not expose their style object;
        # infer the template heading level from the visible numbering when needed.
        try:
            style=block.style.name if block.style else 'Normal'
        except Exception:
            style='Normal'
        if style == 'Normal':
            if re.match(r'^第[一二三四五六七八九十百0-9]+章', text.strip()) or text.strip() in ('摘要','Abstract','参考文献','致谢'):
                style='Heading 1'
            elif re.match(r'^\d+\.\d+\.\d+\s*', text.strip()):
                style='Heading 3'
            elif re.match(r'^\d+\.\d+\s*', text.strip()) or re.match(r'^[一二三四五六七八九十]+、', text.strip()):
                style='Heading 2'
        if style.startswith('Heading 1'): p=add_heading(dst,text,1)
        elif style.startswith('Heading 2'): p=add_heading(dst,text,2)
        elif style.startswith('Heading 3'): p=add_heading(dst,text,3)
        elif style=='Title':
            p=dst.add_paragraph(style='Title'); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent=Cm(0)
            r=p.add_run(text); set_run_font(r,east='黑体',size=18,bold=True)
        elif style=='参考文献列表' or text.startswith('['):
            p=dst.add_paragraph(style='参考文献列表'); r=p.add_run(text); set_run_font(r,size=10.5)
        else:
            p=dst.add_paragraph(style='Normal'); p.paragraph_format.first_line_indent=Cm(0.74)
            r=p.add_run(text); set_run_font(r,size=10.5)
    if insert_toc_before and not inserted: add_toc(dst)

def add_toc(doc):
    doc.add_page_break()
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent=Cm(0)
    r=p.add_run('目 录'); set_run_font(r,east='黑体',size=16,bold=True)
    p=doc.add_paragraph(); p.paragraph_format.first_line_indent=Cm(0)
    add_field(p, 'TOC \\o "1-3" \\h \\z \\u')
    for r in p.runs: set_run_font(r,size=10.5)
    doc.add_page_break()

def add_cover(doc, report_type='thesis'):
    add_center(doc,'本科毕业设计（论文）',22,True,'黑体',6)
    add_center(doc,'（2027届）',14,True,'黑体',20)
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(18); p.paragraph_format.space_after=Pt(18); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent=Cm(0)
    r=p.add_run('题    目：'+TITLE); set_run_font(r,east='黑体',size=16,bold=True)
    fields=[('学    院',SCHOOL+' 数理学院'),('专    业','应用统计学'),('班    级',CLASS_NAME),('姓    名',STUDENT),('学    号',STUDENT_ID),('指导教师',ADVISOR),('完成日期','2027年4月')]
    for k,v in fields:
        p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent=Cm(0); p.paragraph_format.space_after=Pt(4)
        r=p.add_run(f'{k}：{v}'); set_run_font(r,size=14)
    doc.add_page_break()
    add_center(doc,'数理学院本科毕业设计（论文）',16,True,'黑体',4)
    add_center(doc,'诚信承诺书',16,True,'黑体',18)
    for txt in [
        f'1、本人郑重承诺，所呈交的毕业设计（论文）是在指导教师{ADVISOR}老师的指导下，按照学校和学院有关规定独立完成的。',
        '2、本人在毕业设计（论文）中引用他人的观点和参考资料均已加以注释和说明。',
        '3、本人承诺在毕业设计（论文）选题和研究过程中没有抄袭他人研究成果和伪造相关数据等行为。',
        '4、在毕业设计（论文）中对侵犯任何方面知识产权的行为，由本人承担相应的法律责任。']:
        add_body(doc,txt)
    add_body(doc,'')
    add_center(doc,'毕业设计（论文）作者签名：________________',12,False,'宋体',4)
    add_center(doc,'班级：'+CLASS_NAME+'    学号：'+STUDENT_ID,12,False,'宋体',4)
    add_center(doc,'2027年   月   日',12,False,'宋体',4)
    doc.add_page_break()

def add_thesis_intro(doc):
    add_center(doc,TITLE,18,True,'黑体',10)
    add_center(doc,EN_TITLE,14,True,'Times New Roman',16)

def clean_proposal_text(text):
    m={
      '三、研究内容与研究问题':'三、研究内容与研究问题',
      '以中文金融社交媒体文本情感三分类（消极、中性、积极）为任务，系统比较传统机器学习、预训练语言模型与大语言模型的表现，并借助统计方法评估大模型优势的显著性、样本效率与可靠性。':'以中文金融社交媒体文本三分类任务为对象，围绕数据质量、模型比较、预测可靠性和失效边界形成可复核的评价框架。',
      '1. 数据分析与预处理：对 FinFE 数据集进行描述性统计（类别分布、文本长度分布、高频词等），完成去重、冲突标签检查和划分一致性检查。':'1. 数据审计与预处理：核查 FinFE 公开文件的重复、冲突和开发数据曝光，固定清洗规则，完成描述性统计和统一数据划分。',
      '2. 多模型对比实验：构建 TF-IDF + 逻辑回归、TF-IDF + SVM、RoBERTa-wwm-ext、Qwen3-8B 零样本/少样本提示、Qwen3-8B + QLoRA 微调共五类模型，比较其分类性能，并进行显著性检验。':'2. 统一模型比较与统计推断：比较 TF-IDF、BERT/RoBERTa 和 Qwen3、Qwen2.5、GLM 等大模型的提示与 LoRA 微调结果，分别考察训练随机性和测试样本配对不确定性。',
      '3. 样本量实验：在不同规模的训练子集上训练各模型，分析学习曲线和“模型 × 样本量”交互效应，估计大模型优势不再显著的临界样本量。':'3. 可靠性与决策分析：使用 ECE、Brier、NLL、温度缩放、选择性预测和保形预测，区分概率校准、拒答后准确率与集合覆盖。',
      '4. 模型规模实验：对 Qwen3-1.7B、4B、8B 分别进行 QLoRA 微调，比较性能、显存占用与训练时间。':'4. 失效边界与资源消融：分析类别条件混淆、固定规则抽样案例，以及样本量、LoRA 秩和量化精度的探索性影响，明确结论的外推范围。',
      '5. 可靠性与误差分析：分析各模型的置信度校准情况，尝试温度缩放改进校准；开展选择性预测分析，考察拒绝低置信度样本后准确率的提升；对错误样本进行分类归纳和统计检验。':'',
      '（四）实验设计':'（四）实验设计（按三个研究问题组织）',
      '• 实验一（RQ1）：全量训练数据下比较五类模型，进行显著性检验与区间估计。':'• 实验一（RQ1）：在统一清洗和划分上比较基线、编码器和 LoRA 模型，报告多种子结果、McNemar 检验、配对 Bootstrap 区间及多重比较校正。',
      '• 实验二（RQ2）：训练样本量取 100、250、500、1000、2000、4000 及全量（8802），每个规模重复抽样 3 次，绘制学习曲线并进行双因素方差分析；在每个样本量上对大模型与 BERT 的差异进行显著性检验，并用 Bootstrap 方法估计“优势不再显著”的临界样本量及其置信区间。':'• 实验二（RQ2）：在保存的预测概率上开展校准、温度交叉拟合、选择性预测和保形预测，分别报告适用条件及内部评估限制。',
      '• 实验三（RQ3）：对 Qwen3-1.7B、4B、8B 进行 QLoRA 微调，比较性能与计算成本，并与实验二结合分析“小模型 + 多数据”与“大模型 + 少数据”的取舍。':'• 实验三（RQ3）：结合混淆矩阵、固定规则错误案例和资源消融，分析模型在中性类、混合态度及上下文不足文本上的失效，并讨论数据质量与资源配置边界。',
      '• 实验四（RQ4）：计算各模型的 ECE 与 Brier 分数，绘制可靠性图，比较温度缩放前后的校准效果；按置信度从高到低逐步提高拒识比例，绘制覆盖率-准确率曲线，比较各模型的 AURC，回答“只处理模型最有把握的 80% 样本时准确率能提高多少”等实际问题；对错误样本按反讽、否定、专业术语、中性模糊等类型归纳，并进行卡方检验。':'',
      '本文拟从统计学视角弥补上述不足。':'本文拟从统计学视角提供条件性、可复核的实证证据。',
    }
    return m.get(text,text)

def transform_proposal(text):
    return clean_proposal_text(text)

def build_proposal():
    src=Document(ROOT/'docs'/'thesis-proposal.docx')
    doc=setup_doc(Document())
    add_header_footer(doc,'本科毕业论文开题报告')
    add_center(doc,'本科毕业论文开题报告',20,True,'黑体',12)
    add_center(doc,TITLE,16,True,'黑体',20)
    rows=[['项目','内容'],['论文题目',TITLE],['学生姓名',STUDENT],['学号',STUDENT_ID],['专业','应用统计学'],['指导教师',ADVISOR],['计划完成时间','2027年1月15日前提交初稿']]
    add_table(doc,rows,font_size=11)
    doc.add_page_break()
    # copy body, skipping old identity and old RQ table; replace key plans
    def skip(rows): return rows and rows[0][:1]==['项目'] or (rows and rows[0][:1]==['编号'])
    copy_source_blocks(src,doc,transform=transform_proposal,skip_table=skip)
    # Add corrected RQ table after text copy; place as appendix note to ensure visible and unambiguous
    add_heading(doc,'研究问题（与论文正文统一）',2)
    rq=[['编号','研究问题'],['RQ1','在统一数据审计和清洗规则下，LoRA 微调大模型相对 TF-IDF 和 RoBERTa 的性能差异是否稳定、是否具有统计证据支持？'],['RQ2','模型置信度能否支持校准、选择性预测和保形预测等不同决策？这些证据的适用边界是什么？'],['RQ3','模型主要在哪些类别和文本边界上失效，资源消融与错误案例能支持多大范围的外推？']]
    add_table(doc,rq,font_size=10)
    add_heading(doc,'学院时间节点（按用户提供的安排）',2)
    schedule=[['截止时间','完成事项'],['2026年11月15日前','全体学生完成并在系统提交《开题报告》'],['2026年11月19日前','指导老师完成《开题报告》审核'],['2026年12月19日前','学生完成并在系统提交《文献综述》'],['2026年12月23日前','指导老师完成《文献综述》审核'],['2027年1月15日前','学生完成论文初稿提交'],['2027年2月26日前','指导老师完成论文中期检查'],['2027年3月3日前','学院督导完成论文中期检查'],['2027年4月2日前','学生完成论文终稿系统提交'],['2027年4月14日前','指导老师完成评阅'],['2027年4月19日前','评阅教师完成交叉评阅'],['2027年5月5日','答辩']]
    add_table(doc,schedule,font_size=10)
    path=OUT/'开题报告_基于LoRA微调的大语言模型中文金融情感分类研究.docx'; doc.save(path); return path

def build_literature():
    src=Document(ROOT/'docs'/'literature-review.docx')
    doc=setup_doc(Document()); add_header_footer(doc,'文献综述')
    add_center(doc,'文献综述',20,True,'黑体',10); add_center(doc,TITLE,16,True,'黑体',12)
    add_center(doc,'学生姓名：'+STUDENT+'    学号：'+STUDENT_ID+'    专业：应用统计学    指导教师：'+ADVISOR,11,False,'宋体',12)
    # skip identity table; copy rich review content
    def skip(rows): return rows and rows[0][:1]==['项目']
    copy_source_blocks(src,doc,transform=lambda t: t,skip_table=skip)
    path=OUT/'文献综述_基于LoRA微调的大语言模型中文金融情感分类研究.docx'; doc.save(path); return path

def build_thesis():
    src=Document(ROOT/'docs'/'thesis-draft.docx')
    doc=setup_doc(Document()); add_header_footer(doc,'数理学院本科毕业设计（论文）')
    add_cover(doc)
    # Add abstract content from source, then TOC before first chapter
    copy_source_blocks(src,doc,transform=lambda t:t,insert_toc_before='第1章 绪论')
    # Add a short document note only if references are missing (not expected)
    path=OUT/'论文初稿_基于LoRA微调的大语言模型中文金融情感分类研究.docx'; doc.save(path); return path

if __name__=='__main__':
    paths=[build_proposal(),build_literature(),build_thesis()]
    for p in paths: print(p)
