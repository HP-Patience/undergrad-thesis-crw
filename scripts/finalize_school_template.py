from __future__ import annotations

from pathlib import Path
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


def set_run_font(run, *, east_asia: str, ascii_font: str = "Times New Roman", size: float, bold=None, underline=None):
    run.font.name = ascii_font
    run.font.size = Pt(size)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), east_asia if attr == "w:eastAsia" else ascii_font)
    if bold is not None:
        run.bold = bold
    if underline is not None:
        run.underline = underline


def set_exact_line_spacing(paragraph, points: float):
    fmt = paragraph.paragraph_format
    fmt.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    fmt.line_spacing = Pt(points)


def clear_runs(paragraph):
    for child in list(paragraph._p):
        if child.tag in {qn("w:r"), qn("w:hyperlink")}:
            paragraph._p.remove(child)


def set_section_header(section, style):
    if not section.header.is_linked_to_previous:
        paragraph = section.header.paragraphs[0]
        paragraph.style = style
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in paragraph.runs:
            set_run_font(run, east_asia="宋体", size=9, bold=False)


def main(in_path: str, out_path: str):
    doc = Document(in_path)

    p8 = doc.paragraphs[8]
    for run in p8.runs:
        set_run_font(run, east_asia="宋体", size=24, bold=True)
    p9 = doc.paragraphs[9]
    for run in p9.runs:
        set_run_font(run, east_asia="宋体", size=16, bold=True)

    p11 = doc.paragraphs[10]
    clear_runs(p11)
    r = p11.add_run("题  目：")
    set_run_font(r, east_asia="黑体", size=18, bold=True, underline=False)
    r = p11.add_run("  ")
    set_run_font(r, east_asia="黑体", size=18, bold=False, underline=True)
    r = p11.add_run("基于LoRA微调的大语言模型")
    set_run_font(r, east_asia="黑体", size=18, bold=False, underline=True)
    r = p11.add_run("        ")
    set_run_font(r, east_asia="黑体", size=18, bold=False, underline=True)
    p11.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p11.paragraph_format.left_indent = Pt(52)
    p11.paragraph_format.right_indent = Pt(0)
    p11.paragraph_format.first_line_indent = Pt(0)
    set_exact_line_spacing(p11, 30)
    p11.paragraph_format.space_before = Pt(0)
    p11.paragraph_format.space_after = Pt(0)

    p12 = doc.paragraphs[11]
    clear_runs(p12)
    r = p12.add_run("          ")
    set_run_font(r, east_asia="黑体", size=18, bold=False, underline=True)
    r = p12.add_run("中文金融情感分类研究")
    set_run_font(r, east_asia="黑体", size=18, bold=False, underline=True)
    r = p12.add_run("                    ")
    set_run_font(r, east_asia="黑体", size=18, bold=False, underline=True)
    p12.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p12.paragraph_format.left_indent = Pt(52)
    p12.paragraph_format.right_indent = Pt(0)
    p12.paragraph_format.first_line_indent = Pt(0)
    set_exact_line_spacing(p12, 30)
    p12.paragraph_format.space_before = Pt(0)
    p12.paragraph_format.space_after = Pt(0)

    for idx in range(14, 21):
        paragraph = doc.paragraphs[idx]
        for run in paragraph.runs:
            set_run_font(run, east_asia="黑体", size=18, bold=False)
        paragraph.paragraph_format.left_indent = Pt(63)
        paragraph.paragraph_format.first_line_indent = Pt(0)
        set_exact_line_spacing(paragraph, 35)
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)

    pledge_title = doc.paragraphs[22]
    pledge_title.paragraph_format.page_break_before = True
    for idx in (22, 23):
        paragraph = doc.paragraphs[idx]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in paragraph.runs:
            set_run_font(run, east_asia="黑体", size=15, bold=True)
        set_exact_line_spacing(paragraph, 28)
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
    for idx in range(24, 31):
        paragraph = doc.paragraphs[idx]
        for run in paragraph.runs:
            set_run_font(run, east_asia="宋体", size=14, bold=False)
        paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)

    header_style = doc.styles["Header"]
    for section in doc.sections[2:]:
        set_section_header(section, header_style)

    if len(doc.tables) >= 8:
        table = doc.tables[7]
        table.autofit = False
        widths = [110, 40, 95, 85, 106]
        for column, width in zip(table.columns, widths):
            column.width = Pt(width)
        for row in table.rows:
            for column_index, width in enumerate(widths):
                try:
                    row.cells[column_index].width = Pt(width)
                except IndexError:
                    pass
        for cell in table.rows[0].cells:
            for paragraph in cell.paragraphs:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                paragraph.paragraph_format.first_line_indent = Pt(0)

    # Match the template's 16 pt TOC heading.
    for paragraph in doc.paragraphs:
        if paragraph.text.replace(" ", "") == "目录":
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.keep_with_next = True
            for run in paragraph.runs:
                set_run_font(run, east_asia="黑体", size=16, bold=True)
            break

    # Repeat table headers across pages and stop individual rows from splitting.
    for table in doc.tables:
        if table.rows:
            tr_pr = table.rows[0]._tr.get_or_add_trPr()
            if tr_pr.find(qn("w:tblHeader")) is None:
                tr_pr.append(OxmlElement("w:tblHeader"))
        for row in table.rows:
            tr_pr = row._tr.get_or_add_trPr()
            if tr_pr.find(qn("w:cantSplit")) is None:
                tr_pr.append(OxmlElement("w:cantSplit"))

    # Keep short tables on one page together with their captions.
    for paragraph in doc.paragraphs:
        stripped = paragraph.text.strip()
        if stripped.startswith("表 ") or stripped.startswith("表4-") or stripped.startswith("表 4-"):
            paragraph.paragraph_format.keep_with_next = True
    if len(doc.tables) >= 9:
        small_table = doc.tables[8]
        for row in small_table.rows[:-1]:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    paragraph.paragraph_format.keep_with_next = True

    # Keep a figure and its caption on the same page.
    paragraphs = list(doc.paragraphs)
    for index, paragraph in enumerate(paragraphs[:-1]):
        if paragraph._p.xpath(".//w:drawing"):
            next_text = paragraphs[index + 1].text.strip()
            if next_text.startswith("图"):
                paragraph.paragraph_format.keep_with_next = True
    in_appendix = False
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if text == "附录1 复现资产清单":
            in_appendix = True
            continue
        if in_appendix and text:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in paragraph.runs:
                set_run_font(run, east_asia="宋体", size=10.5, bold=False)

    doc.save(out_path)
    print(f"saved={Path(out_path).resolve()}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: finalize_school_template.py INPUT.docx OUTPUT.docx")
    main(sys.argv[1], sys.argv[2])



