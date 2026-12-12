from __future__ import annotations

"""Fill the university Word template in place at OOXML level.

This script deliberately starts from a byte-for-byte copy of the school
 template. It edits only the document XML (and the updateFields switch in
 settings.xml), reuses the template's existing body nodes as hosts wherever
 possible, and inserts source XML nodes only at the existing body anchor.
"""
from copy import deepcopy
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
from lxml import etree

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "template" / "数理学院本科毕业设计（论文）正文模板20260929.docx"
SOURCE = ROOT / "docs" / "thesis-draft.docx"
OUT = ROOT / "outputs" / "final" / "论文初稿_模板就地填充_基于LoRA微调的大语言模型中文金融情感分类研究.docx"
REPORT = ROOT / "outputs" / "final" / "论文初稿_模板就地填充_核验报告.txt"

WNS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
RNS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PRNS = "http://schemas.openxmlformats.org/package/2006/relationships"
XMLNS = "http://www.w3.org/XML/1998/namespace"
NS = {"w": WNS, "r": RNS, "pr": PRNS}

def qn(ns: str, local: str) -> str:
    return f"{{{ns}}}{local}"

def text_of(p) -> str:
    return "".join(p.xpath(".//w:t/text()", namespaces=NS)).strip()

def paragraph_texts(body):
    return [text_of(p) for p in body if p.tag == qn(WNS, "p")]

def set_text(p, text: str, style_id: str | None = None) -> None:
    """Replace a paragraph's visible content while keeping its paragraph node."""
    ppr = p.find(qn(WNS, "pPr"))
    old_rpr = None
    first_r = p.find(qn(WNS, "r"))
    if first_r is not None:
        old_rpr = first_r.find(qn(WNS, "rPr"))
    if ppr is None:
        ppr = etree.Element(qn(WNS, "pPr"))
        p.insert(0, ppr)
    if style_id:
        ps = ppr.find(qn(WNS, "pStyle"))
        if ps is None:
            ps = etree.SubElement(ppr, qn(WNS, "pStyle"))
        ps.set(qn(WNS, "val"), style_id)
    for child in list(p):
        if child is not ppr:
            p.remove(child)
    if text:
        r = etree.SubElement(p, qn(WNS, "r"))
        if old_rpr is not None:
            r.append(deepcopy(old_rpr))
        t = etree.SubElement(r, qn(WNS, "t"))
        if text[:1].isspace() or text[-1:].isspace():
            t.set(qn(XMLNS, "space"), "preserve")
        t.text = text

def replace_p_with_source(host, source_p, style_id: str, rel_map: dict[str, str]) -> None:
    """Keep host p/pPr, copy source runs/drawings and apply template style."""
    host_ppr = host.find(qn(WNS, "pPr"))
    if host_ppr is None:
        host_ppr = etree.Element(qn(WNS, "pPr"))
        host.insert(0, host_ppr)
    # Preserve the host's section property, since it is part of the school
    # template's page/header/footer structure. Remove sample pagination only.
    section = host_ppr.find(qn(WNS, "sectPr"))
    for child in list(host_ppr):
        if child is not section:
            host_ppr.remove(child)
    ps = etree.SubElement(host_ppr, qn(WNS, "pStyle"))
    ps.set(qn(WNS, "val"), style_id)
    for child in list(host):
        if child is not host_ppr:
            host.remove(child)
    for child in source_p:
        if child.tag == qn(WNS, "pPr"):
            continue
        copied = deepcopy(child)
        remap_relationships(copied, rel_map)
        host.append(copied)

def remap_relationships(element, rel_map: dict[str, str]) -> None:
    for node in element.iter():
        for attr in (qn(RNS, "embed"), qn(RNS, "link"), qn(RNS, "id")):
            value = node.get(attr)
            if value in rel_map:
                node.set(attr, rel_map[value])

def map_style(style_id: str | None, paragraph_text: str = "") -> str:
    if style_id in {"Heading1", "heading 1"}:
        return "2"
    if style_id in {"Heading2", "heading 2"}:
        return "3"
    if style_id in {"Heading3", "heading 3"}:
        return "4"
    if paragraph_text.startswith("[") and len(paragraph_text) > 3:
        return "15"
    return "1"

def source_style_id(p) -> str | None:
    vals = p.xpath("./w:pPr/w:pStyle/@w:val", namespaces=NS)
    return vals[0] if vals else None

def normalize_source_styles(element, template_style_ids: set[str]) -> None:
    for ps in element.xpath(".//w:pStyle", namespaces=NS):
        old = ps.get(qn(WNS, "val"))
        new = map_style(old, text_of(element)[:100])
        ps.set(qn(WNS, "val"), new if new in template_style_ids else "1")
    for ts in element.xpath(".//w:tblStyle", namespaces=NS):
        old = ts.get(qn(WNS, "val"))
        if old not in template_style_ids:
            ts.set(qn(WNS, "val"), "11")

def copy_into_existing_table(host_tbl, source_tbl, rel_map, template_style_ids):
    """Reuse the template table element; replace its XML children with source rows."""
    for child in list(host_tbl):
        host_tbl.remove(child)
    copied = deepcopy(source_tbl)
    remap_relationships(copied, rel_map)
    normalize_source_styles(copied, template_style_ids)
    for child in copied:
        host_tbl.append(child)

def hide_old_paragraph(p) -> None:
    """Retain a sample paragraph node but make it consume no visible content."""
    ppr = p.find(qn(WNS, "pPr"))
    if ppr is None:
        ppr = etree.Element(qn(WNS, "pPr"))
        p.insert(0, ppr)
    for name in ("pageBreakBefore",):
        x = ppr.find(qn(WNS, name))
        if x is not None:
            ppr.remove(x)
    # Remove sample runs, leaving the paragraph node in the document tree.
    for child in list(p):
        if child is not ppr:
            p.remove(child)
    r = etree.SubElement(p, qn(WNS, "r"))
    rpr = etree.SubElement(r, qn(WNS, "rPr"))
    etree.SubElement(rpr, qn(WNS, "vanish"))
    t = etree.SubElement(r, qn(WNS, "t"))
    t.text = "模板保留节点"

def make_toc_field(p) -> None:
    ppr = p.find(qn(WNS, "pPr"))
    if ppr is None:
        ppr = etree.Element(qn(WNS, "pPr"))
        p.insert(0, ppr)
    ps = ppr.find(qn(WNS, "pStyle"))
    if ps is None:
        ps = etree.SubElement(ppr, qn(WNS, "pStyle"))
    ps.set(qn(WNS, "val"), "1")
    for child in list(p):
        if child is not ppr:
            p.remove(child)
    r = etree.SubElement(p, qn(WNS, "r"))
    fld_begin = etree.SubElement(r, qn(WNS, "fldChar")); fld_begin.set(qn(WNS, "fldCharType"), "begin")
    r2 = etree.SubElement(p, qn(WNS, "r"))
    instr = etree.SubElement(r2, qn(WNS, "instrText")); instr.set(qn(XMLNS, "space"), "preserve"); instr.text = ' TOC \\o "1-3" \\h \\z \\u '
    r3 = etree.SubElement(p, qn(WNS, "r"))
    sep = etree.SubElement(r3, qn(WNS, "fldChar")); sep.set(qn(WNS, "fldCharType"), "separate")
    r4 = etree.SubElement(p, qn(WNS, "r")); t = etree.SubElement(r4, qn(WNS, "t")); t.text = "（打开文档后更新目录）"
    r5 = etree.SubElement(p, qn(WNS, "r")); end = etree.SubElement(r5, qn(WNS, "fldChar")); end.set(qn(WNS, "fldCharType"), "end")

def find_text(body, exact: str):
    for p in body:
        if p.tag == qn(WNS, "p") and text_of(p) == exact:
            return p
    return None

def add_update_fields(settings_bytes: bytes) -> bytes:
    root = etree.fromstring(settings_bytes)
    node = root.find(qn(WNS, "updateFields"))
    if node is None:
        node = etree.SubElement(root, qn(WNS, "updateFields"))
    node.set(qn(WNS, "val"), "true")
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone="yes")

def prepare_relationships(template_rels, source_rels, template_names, source_zip):
    root = etree.fromstring(template_rels)
    source_root = etree.fromstring(source_rels)
    used = {x.get("Id") for x in root}
    rel_map: dict[str, str] = {}
    added_media: dict[str, bytes] = {}
    n = 1
    for rel in source_root:
        rid = rel.get("Id")
        typ = rel.get("Type", "")
        target = rel.get("Target", "")
        if typ.endswith("/image"):
            new_id = f"rIdSrcImg{n}"; n += 1
            while new_id in used:
                new_id = f"rIdSrcImg{n}"; n += 1
            used.add(new_id)
            source_name = target.lstrip("/")
            if not source_name.startswith("word/"):
                source_name = "word/" + source_name
            suffix = Path(target).suffix or ".bin"
            new_target = f"media/thesis_{n-1}{suffix}"
            old_zip_name = source_name
            added_media[f"word/{new_target}"] = source_zip.read(old_zip_name)
            x = etree.SubElement(root, rel.tag)
            x.attrib.update(rel.attrib)
            x.set("Id", new_id); x.set("Target", new_target)
            rel_map[rid] = new_id
        elif typ.endswith("/hyperlink"):
            new_id = f"rIdSrcLink{n}"; n += 1
            while new_id in used:
                new_id = f"rIdSrcLink{n}"; n += 1
            used.add(new_id)
            x = etree.SubElement(root, rel.tag); x.attrib.update(rel.attrib); x.set("Id", new_id)
            rel_map[rid] = new_id
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone="yes"), rel_map, added_media

def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(TEMPLATE) as tz, ZipFile(SOURCE) as sz:
        template_doc = etree.fromstring(tz.read("word/document.xml"))
        source_doc = etree.fromstring(sz.read("word/document.xml"))
        template_body = template_doc.find(qn(WNS, "body"))
        source_body = source_doc.find(qn(WNS, "body"))
        template_style_root = etree.fromstring(tz.read("word/styles.xml"))
        template_style_ids = {x.get(qn(WNS, "styleId")) for x in template_style_root.xpath("./w:style", namespaces=NS)}
        template_rels, rel_map, added_media = prepare_relationships(
            tz.read("word/_rels/document.xml.rels"), sz.read("word/_rels/document.xml.rels"), set(tz.namelist()), sz
        )
        template_original_body_children = len(template_body)
        template_original_tables = len(template_body.xpath("./w:tbl", namespaces=NS))
        body_list = list(template_body)
        # Identity and cover fields are edited in the template's own paragraphs.
        cover = {11: "题  目：      基于LoRA微调的大语言模型中文金融情感分类研究",
                 12: "", 13: "", 14: "学    院:          数理学院", 15: "专　　业:          应用统计学",
                 16: "班    级:           23统计2", 17: "姓    名:           陈荣伟", 18: "学    号:          23211040218",
                 19: "指导老师:           钱乐旦", 20: "完成日期:           2027. 4. 9", 24: "", 25: "",
                 26: "1、本人郑重地承诺所呈交的毕业设计（论文），是在指导教师 钱乐旦老师的指导下严格按照学校和学院有关规定完成的。",
                 27: "", 33: "（此处插入电子签名）", 34: "毕业设计（论文）作者签名：", 36: "班级：23统计2    学号：23211040218", 37: "", 38: "2027 年 4 月 9 日",
                 40: "基于LoRA微调的大语言模型中文金融情感分类研究", 41: "", 42: "摘要", 43: "", 51: "LoRA Fine-Tuning of Large Language Models for Chinese Financial Sentiment Classification",
                 55: "Abstract", 56: "", 58: "", 60: "", 61: "", 62: "目      录"}
        for idx, value in cover.items():
            if idx < len(body_list) and body_list[idx].tag == qn(WNS, "p"):
                set_text(body_list[idx], value)
        src_ps = [x for x in source_body if x.tag == qn(WNS, "p")]
        src_by_text = {text_of(p): p for p in src_ps}
        # Copy the source abstract into the template's existing abstract slots.
        abstract = " ".join(text_of(p) for p in src_ps[1:5])
        english = " ".join(text_of(p) for p in src_ps[7:11])
        keywords = next((text_of(p) for p in src_ps if text_of(p).startswith("关键词")), "关键词：大语言模型；LoRA 微调；金融情感分析；统计检验；置信度校准")
        en_keywords = next((text_of(p) for p in src_ps if text_of(p).startswith("Keywords")), "Keywords: large language models; LoRA fine-tuning; financial sentiment analysis; statistical testing; confidence calibration")
        set_text(body_list[43], abstract); set_text(body_list[45], keywords)
        set_text(body_list[56], english); set_text(body_list[58], en_keywords)
        # Remove all template instruction text from the abstract/TOC front matter,
        # retaining the original paragraph nodes. Keep the two keyword rows.
        for idx in [44, 46, 47, 48, 52, 53, 54, 57] + list(range(63, 91)):
            if idx < len(body_list) and body_list[idx].tag == qn(WNS, "p"):
                hide_old_paragraph(body_list[idx])
        make_toc_field(body_list[63])

        # The source main body starts at its first numbered chapter and ends
        # immediately before its final sectPr.
        source_start = next(i for i, x in enumerate(source_body) if x.tag == qn(WNS, "p") and text_of(x).startswith("第1章"))
        source_items = [deepcopy(x) for x in list(source_body)[source_start:] if x.tag != qn(WNS, "sectPr")]
        template_nodes = [x for x in list(template_body)[91:] if x.tag != qn(WNS, "sectPr")]
        p_hosts = [x for x in template_nodes if x.tag == qn(WNS, "p")]
        table_hosts = [x for x in template_nodes if x.tag == qn(WNS, "tbl")]
        used_p = set(); used_tbl = set(); p_cursor = 0; tbl_cursor = 0
        # Keep the template's existing element nodes as hosts, reordering them
        # into the source sequence. Extra source XML is inserted at this anchor.
        anchor = next(x for x in template_body if x.tag == qn(WNS, "sectPr"))
        insert_index = template_body.index(anchor)
        for item in source_items:
            if item.tag == qn(WNS, "p"):
                if p_cursor < len(p_hosts):
                    host = p_hosts[p_cursor]; p_cursor += 1; used_p.add(id(host))
                    template_body.remove(host); template_body.insert(insert_index, host); insert_index += 1
                    st = map_style(source_style_id(item), text_of(item))
                    replace_p_with_source(host, item, st, rel_map)
                else:
                    normalize_source_styles(item, template_style_ids)
                    remap_relationships(item, rel_map)
                    template_body.insert(insert_index, item); insert_index += 1
            elif item.tag == qn(WNS, "tbl"):
                if tbl_cursor < len(table_hosts):
                    host = table_hosts[tbl_cursor]; tbl_cursor += 1; used_tbl.add(id(host))
                    template_body.remove(host); template_body.insert(insert_index, host); insert_index += 1
                    copy_into_existing_table(host, item, rel_map, template_style_ids)
                else:
                    normalize_source_styles(item, template_style_ids)
                    remap_relationships(item, rel_map)
                    template_body.insert(insert_index, item); insert_index += 1
        # Original sample nodes not needed as hosts remain in the copied tree,
        # but are made invisible and take no sample content with them.
        for node in list(template_body)[insert_index:]:
            if node.tag == qn(WNS, "p"):
                hide_old_paragraph(node)
            elif node.tag == qn(WNS, "tbl") and id(node) not in used_tbl:
                for p in node.xpath(".//w:p", namespaces=NS):
                    hide_old_paragraph(p)
        document_bytes = etree.tostring(template_doc, xml_declaration=True, encoding="UTF-8", standalone="yes")
        settings_bytes = add_update_fields(tz.read("word/settings.xml"))
        with ZipFile(OUT, "w", ZIP_DEFLATED) as out:
            for info in tz.infolist():
                name = info.filename
                data = document_bytes if name == "word/document.xml" else settings_bytes if name == "word/settings.xml" else template_doc if False else tz.read(name)
                if name == "word/_rels/document.xml.rels":
                    data = template_rels
                out.writestr(info, data)
            for name, data in added_media.items():
                out.writestr(name, data)
    # Concise machine-readable audit alongside the deliverable.
    with ZipFile(TEMPLATE) as a, ZipFile(OUT) as b:
        unchanged = [n for n in a.namelist() if n not in {"word/document.xml", "word/settings.xml", "word/_rels/document.xml.rels"} and n in b.namelist() and a.read(n) == b.read(n)]
        out_root = etree.fromstring(b.read("word/document.xml")); out_body = out_root.find(qn(WNS, "body"))
        headings = [text_of(p) for p in out_body.xpath("./w:p[w:pPr/w:pStyle[@w:val='2' or @w:val='3' or @w:val='4']]", namespaces=NS) if text_of(p)]
        tables = len(out_body.xpath("./w:tbl", namespaces=NS))
        report = [
            f"template={TEMPLATE}", f"output={OUT}",
            f"original_body_children={template_original_body_children}", f"filled_body_children={len(out_body)}",
            f"original_tables={template_original_tables}", f"filled_tables={tables}",
            f"filled_headings={len(headings)}", f"filled_heading_sample={headings[:8]}",
            f"unchanged_template_entries={len(unchanged)} / {len(a.namelist())}",
            f"media_entries={len([n for n in b.namelist() if n.startswith('word/media/') and not n.endswith('/')])}",
            "settings_updateFields=true", "source_main_inserted_at_template_body_anchor=true",
        ]
        REPORT.write_text("\n".join(report), encoding="utf-8")
    print(OUT)
    print(REPORT)

if __name__ == "__main__":
    main()
