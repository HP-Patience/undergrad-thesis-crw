"""Accept a completed review workbook only after all source cells reconcile."""
import argparse
import csv
import json
from datetime import date
from pathlib import Path

from openpyxl import load_workbook
from src.analysis.dual_coding import ROOT, OUT, TYPES, sha, read_coder, PRED
import hashlib


def collect(path, records):
    book=load_workbook(path,read_only=True,data_only=False)
    try:
        sheet=book['分歧复核']
        expected={row[-1]:row for row in records if row[2]!=row[4]}
        decisions={}
        missing=[]
        for pos,row in enumerate(sheet.iter_rows(min_row=6,min_col=2,max_col=11,values_only=True),6):
            if all(v is None for v in row):
                continue
            key=row[-1]
            if key in decisions or key not in expected or [*row[:6],key]!=expected[key]:
                raise ValueError(f'第 {pos} 行编号重复、编号不匹配或原始字段被改动')
            code,reason=row[6:8]
            if code not in TYPES or not isinstance(reason,str) or not reason.strip() or reason.startswith('='):
                missing.append(pos)
            decisions[key]=(code,reason)
        if decisions.keys()!=expected.keys():
            raise ValueError('复核表缺行，请按原表编号核对')
        if missing:
            raise ValueError(f'{len(missing)} 行尚需填写有效类别和理由，前 5 个行号：{missing[:5]}')
        return decisions
    finally:
        book.close()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('workbook',type=Path)
    parser.add_argument('--sources',nargs=2,required=True,type=Path)
    parser.add_argument('--by',required=True)
    parser.add_argument('--date',type=date.fromisoformat,required=True)
    args=parser.parse_args()
    if not args.by.strip() or args.date>date.today():
        parser.error('请填写实际裁决人代号和完成日期')
    meta=json.loads((OUT/'coding_counts.json').read_text(encoding='utf8'))
    if [sha(p) for p in args.sources]!=meta['source_sha256'] or sha(PRED)!=meta['prediction_sha256']:
        raise ValueError('原始标注文件、顺序或预测文件不匹配')
    with PRED.open(encoding='utf-8-sig',newline='') as f:
        wrong={hashlib.sha256(f'finfe-v1:{i}'.encode()).hexdigest()[:16]:r
               for i,r in enumerate(csv.DictReader(f)) if r['label']!=r['pred']}
    a,b=[read_coder(p,wrong) for p in args.sources]
    records=[[i,wrong[k]['text'],a[k]['code'],a[k]['reason'],b[k]['code'],b[k]['reason'],k]
             for i,k in enumerate(sorted(wrong),2)]
    decisions=collect(args.workbook,records)
    folder=ROOT/'logs/coding'
    folder.mkdir(exist_ok=True,parents=True)
    with (folder/'adjudicated.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['id','text','code','coder','version','reason','reviewer','review','second_reason','final',
                    'decision_reason','decided_by','decision_date','review_sha256'])
        h=sha(args.workbook)
        for _,text,one,r1,two,r2,key in records:
            final,reason=decisions.get(key,(one,'两人首轮一致'))
            w.writerow([key,text,one,a[key]['coder'],'v1',r1,b[key]['coder'],two,r2,final,reason,
                        args.by if key in decisions else '',args.date if key in decisions else '',h])
    print(f'已合并 {len(records)} 条，含 {len(decisions)} 条裁决。')

if __name__=='__main__':
    main()
