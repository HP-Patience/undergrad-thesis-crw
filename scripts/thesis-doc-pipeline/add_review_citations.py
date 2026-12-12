"""Add superscript citations to the approved review; preserve all other package parts."""
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile
import json
import re
from lxml import etree
from docx import Document

ROOT = Path(__file__).resolve().parents[2]
TITLE = '基于LoRA微调的大语言模型中文金融情感分类研究'
SOURCE = ROOT/'outputs/final'/f'文献综述_格式修订版_{TITLE}.docx'
OUT = ROOT/'outputs/final'/f'文献综述_引用角标修订版_{TITLE}.docx'
QA = ROOT/'outputs/analysis/文献综述_引用对应核验.json'
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W}
def q(x): return '{'+W+'}'+x
def text(p): return ''.join(p.xpath('.//w:t/text()', namespaces=NS))

# Indices refer to the approved document's body paragraphs (0-based).
# Each anchor is followed by references to the corresponding source bibliography.
CITATIONS = {
    23: [('基本面价值', [2, 6]), ('沈艳等（2019）', [1])],
    24: [('快速发展', [13, 15]), ('微调数十亿参数的大模型', [19, 20])],
    28: [('Tetlock（2007）', [6]), ('Loughran 和 McDonald（2011）', [7])],
    29: [('Tetlock（2007）与 Loughran 和 McDonald（2011）均属此类', [6, 7])],
    30: [('Malo 等（2014）', [8])],
    31: [('Vaswani 等（2017）', [9]), ('Devlin 等（2019）', [10]), ('Araci（2019）', [11])],
    32: [('一定规模的标注数据才能取得良好效果', [10, 11])],
    33: [('Brown 等（2020）', [13]), ('Kaplan 等（2020）', [14])],
    34: [('Wu 等（2023）', [16])],
    35: [('Hu 等（2022）', [19]), ('Dettmers 等（2023）', [20])],
    36: [('Zhang 等（2023a）', [22]), ('Zhang 等（2023b）', [23]),
         ('Wang 等（2023）', [24]), ('Fatemi 和 Hu（2023）', [25])],
    37: [('Paredes Amorin 等（2025）', [26]), ('Cheng（2025）', [27])],
    38: [('已经在英文数据上得到了初步验证', [22, 25, 26, 27])],
    39: [('Dietterich（1998）', [30]), ('（McNemar, 1947）', [29]),
         ('Efron 和 Tibshirani（1993）', [31]), ('Holm（1979）', [32])],
    40: [('Guo 等（2017）', [33]), ('Balabanov 和 Linander（2024）', [34])],
    41: [('Chow（1970）', [35]), ('Geifman 和 El-Yaniv（2017）', [36])],
    43: [('游家兴和吴静（2012）', [2]), ('段江娇等（2017）', [3]),
         ('部慧等（2018）', [4]), ('石善冲等（2018）', [5])],
    44: [('中文社交媒体文本对股票市场具有信息含量', [2, 3, 4, 5])],
    45: [('Cui 等（2021）', [12])],
    46: [('Yang 等（2025）', [15])],
    47: [('Yang 等（2023）', [17]), ('Lu 等（2023）', [18])],
    48: [('Zheng 等（2024）', [21])],
    49: [('Paredes Amorin 等（2025）', [26])],
    50: [('Lu 等（2023）', [18]), ('Lan 等（2023）', [28])],
    53: [('中外金融文本情绪对资产价格具有信息含量', [2, 3, 4, 5, 6, 7]),
         ('LoRA/QLoRA 使大模型微调在普通硬件上成为可能', [19, 20]),
         ('及其在少量数据下的良好表现', [22, 25, 26, 27])],
    54: [('参数高效微调降低了大模型适配领域任务的成本', [19, 20])],
    55: [('之间也存在差异', [18, 26, 28])],
    56: [('结合重复实验、配对检验、Bootstrap 区间和多重比较校正', [30, 31, 32])],
    57: [('分别对应不同的评价目标', [33, 35, 36, 37]),
         ('整体边际覆盖也不等同于每条预测的条件正确率', [37])],
}
EXTRA_REF = ('Angelopoulos A N, Bates S. A gentle introduction to conformal prediction '
             'and distribution-free uncertainty quantification[EB/OL]. '
             '2021[2026-11-15]. https://arxiv.org/abs/2107.07511.')


def label(numbers):
    """Format one ordered citation, combining runs of three or more numbers."""
    numbers = sorted(set(numbers))
    groups = []
    i = 0
    while i < len(numbers):
        end = i
        while end+1 < len(numbers) and numbers[end+1] == numbers[end]+1:
            end += 1
        if end-i >= 2:
            groups.append(f'{numbers[i]}-{numbers[end]}')
        else:
            groups.extend(str(n) for n in numbers[i:end+1])
        i = end+1
    return '['+','.join(groups)+']'


def add_run(p, value, props, superscript=False):
    if not value:
        return
    r = etree.SubElement(p, q('r'))
    rp = deepcopy(props)
    for old in list(rp.findall(q('vertAlign'))):
        rp.remove(old)
    if superscript:
        va = etree.SubElement(rp, q('vertAlign'))
        va.set(q('val'), 'superscript')
    r.append(rp)
    t = etree.SubElement(r, q('t'))
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    t.text = value


def main():
    with ZipFile(SOURCE) as z:
        root = etree.fromstring(z.read('word/document.xml'))
    body = root.find(q('body'))
    paragraphs = body.findall(q('p'))
    originals = [text(p) for p in paragraphs]
    refs = {int(m.group(1)): (i, m.group(2)) for i,p in enumerate(paragraphs)
            if (m := re.match(r'^\[(\d+)\]\s*(.+)$', text(p)))}
    assert set(refs) == set(range(1,37))
    old_to_new = {}
    annotations = []
    for index, anchors in sorted(CITATIONS.items()):
        p = paragraphs[index]
        original = text(p)
        props = p.find(q('r')).find(q('rPr'))
        props = deepcopy(props)
        insertions = []
        for anchor, old_ids in anchors:
            assert original.count(anchor) == 1, (index, anchor)
            for old in old_ids:
                assert old in refs or old == 37
                if old not in old_to_new:
                    old_to_new[old] = len(old_to_new)+1
            marker = label([old_to_new[old] for old in old_ids])
            insertions.append((original.index(anchor)+len(anchor), marker, anchor, old_ids))
        assert [x[0] for x in insertions] == sorted(x[0] for x in insertions), index
        for el in list(p):
            if el.tag != q('pPr'):
                p.remove(el)
        cursor = 0
        for end, marker, anchor, old_ids in insertions:
            add_run(p, original[cursor:end], props)
            add_run(p, marker, props, True)
            annotations.append({'paragraph':index, 'anchor':anchor,
                                'citation':marker, 'source_ids':old_ids,
                                'entries':[refs[old][1] if old != 37 else EXTRA_REF for old in old_ids]})
            cursor = end
        add_run(p, original[cursor:], props)
    assert set(old_to_new) == set(range(1,38)), sorted(set(range(1,38))-set(old_to_new))
    # Reuse each bibliography paragraph; add only the one newly cited source.
    ref_hosts = [paragraphs[refs[n][0]] for n in range(1,37)]
    extra_host = deepcopy(ref_hosts[-1])
    ref_hosts[-1].addnext(extra_host)
    ref_hosts.append(extra_host)
    for (old,new), p in zip(old_to_new.items(), ref_hosts):
        value = refs[old][1] if old != 37 else EXTRA_REF
        props = deepcopy(p.find(q('r')).find(q('rPr')))
        for el in list(p):
            if el.tag != q('pPr'):
                p.remove(el)
        add_run(p, f'[{new}] {value}', props)
    xml = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)
    with ZipFile(SOURCE) as zin, ZipFile(OUT, 'w') as zout:
        for info in zin.infolist():
            zout.writestr(info, xml if info.filename == 'word/document.xml' else zin.read(info.filename))
    # Reopen the deliverable and verify true superscript, ordering and text preservation.
    d = Document(OUT)
    source = Document(SOURCE)
    assert len(d.tables) == len(source.tables) == 2
    assert len(d.sections) == len(source.sections) == 1
    seen = []
    count = 0
    for i, p in enumerate(d.paragraphs[:60]):
        normal = ''.join(r.text for r in p.runs if r.font.superscript is not True)
        assert normal == originals[i], (i, normal, originals[i])
        assert etree.tostring(p._p.find(q('pPr'))) == etree.tostring(source.paragraphs[i]._p.find(q('pPr'))), i
        for r in p.runs:
            if r.font.superscript is True:
                assert re.fullmatch(r'\[[\d,\-]+\]', r.text)
                count += 1
                for part in r.text[1:-1].split(','):
                    nums = list(range(int(part.split('-')[0]),int(part.split('-')[1])+1)) if '-' in part else [int(part)]
                    for number in nums:
                        if number not in seen:
                            seen.append(number)
    assert count == len(annotations)
    assert seen == list(range(1,38)), seen
    bibliography = [p for p in d.paragraphs if re.match(r'^\[\d+\]', p.text)]
    assert len(bibliography) == 37
    for new, p in enumerate(bibliography, 1):
        old = next(old for old,n in old_to_new.items() if n == new)
        expected = refs[old][1] if old != 37 else EXTRA_REF
        assert p.text == f'[{new}] {expected}'
        assert not any(r.font.superscript for r in p.runs)
    with ZipFile(SOURCE) as a, ZipFile(OUT) as b:
        assert a.namelist() == b.namelist()
        assert [n for n in a.namelist() if a.read(n) != b.read(n)] == ['word/document.xml']
    QA.write_text(json.dumps({'output':str(OUT), 'superscript_markers':count,
                              'reference_count':37, 'old_to_new':old_to_new,
                              'checks':'body text/pPr preserved; all references cited; sequential first appearance; true superscript; only document.xml changed',
                              'annotations':annotations}, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'{OUT}\nSuperscript citations: {count}; references: 37; all checks passed.')
    return OUT

if __name__ == '__main__':
    main()
