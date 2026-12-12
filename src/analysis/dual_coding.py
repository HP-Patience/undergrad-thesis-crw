"""Paired first-pass coding. Keep the two source workbooks and row exports private."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import chi2_contingency, norm
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import proportion_confint

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'outputs/analysis/extension'
PRED = ROOT / 'outputs/predictions/Qwen3-8B_lora_r16_s42.csv'
TYPES = ['反讽', '否定', '专业术语', '中性模糊', '其他']
SEED = 20261213
B = 50000


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_coder(path, expected):
    from openpyxl import load_workbook
    book = load_workbook(path, read_only=True, data_only=False)
    try:
        it = book.active.values
        headers = next(it)
        assert headers == ('id','text','code','coder','version','reason','reviewer','review','final')
        rows = {}
        for values in it:
            if all(v is None for v in values):
                continue
            row = dict(zip(headers, values, strict=True))
            key = row['id']
            assert key not in rows and key in expected
            assert row['text'] == expected[key]['text'] and row['version'] == 'v1'
            assert row['code'] in TYPES and all(isinstance(row[k],str) and row[k].strip() and not row[k].startswith('=') for k in ['coder','reason'])
            assert not any(row[k] for k in ('reviewer','review','final'))
            rows[key] = row
        assert rows.keys() == expected.keys() and len({r['coder'] for r in rows.values()}) == 1
        return rows
    finally:
        book.close()


def agreement(matrix):
    # Paired bootstrap of comments, equivalently resample the 25 joint cells.
    def score(x):
        n = x.sum(axis=(-2,-1))
        po = np.trace(x, axis1=-2, axis2=-1) / n
        pe = (x.sum(-2) * x.sum(-1)).sum(-1) / n**2
        return po, (po-pe)/(1-pe)
    po, kappa = score(matrix)
    samples = np.random.default_rng(SEED).multinomial(matrix.sum(), matrix.ravel()/matrix.sum(), size=B)
    rates, kappas = score(samples.reshape(B,5,5))
    return dict(matches=int(matrix.trace()), conflicts=int(matrix.sum()-matrix.trace()),
                agreement=float(po), kappa=float(kappa), agreement_ci=np.quantile(rates,[.025,.975]).tolist(),
                kappa_ci=np.quantile(kappas,[.025,.975]).tolist())


def association(tab):
    # Rows = language codes or observed classes; columns = sentiments or correctness.
    keep = tab.sum(1)>0
    obs = tab[keep]
    stat, p, df, exp = chi2_contingency(obs,correction=False)
    n = obs.sum()
    z = (obs-exp)/np.sqrt(exp*(1-obs.sum(1,keepdims=True)/n)*(1-obs.sum(0,keepdims=True)/n))
    method = 'Pearson'
    if exp.min()<5:
        nr,nc=obs.shape
        x=np.repeat(np.arange(nr)*nc,obs.sum(1))
        y=np.repeat(np.arange(nc),obs.sum(0))
        rng=np.random.default_rng(SEED)
        hits=0
        for _ in range(B):
            sim=np.bincount(x+rng.permutation(y),minlength=obs.size).reshape(obs.shape)
            hits += (((sim-exp)**2/exp).sum() >= stat-1e-12)
        p=(hits+1)/(B+1)
        method='fixed margins, permutation with plus-one correction'
    return dict(table=tab.tolist(),counts=tab.sum(1).tolist(),shares=(tab.sum(1)/n).tolist(),
                nonempty_rows=np.flatnonzero(keep).tolist(),expected_min=float(exp.min()),method=method,
                chi2=float(stat),df=int(df),p=float(p),V=float(np.sqrt(stat/(n*min(obs.shape[0]-1,obs.shape[1]-1)))),
                adjusted_residuals=z.tolist())


def analyze(aggregate):
    matrix = np.array(aggregate['coder_matrix'])
    tabs = [np.array(t) for t in aggregate['by_sentiment']]
    cm = np.array(aggregate['confusion'])
    errors = cm.sum(1)-cm.diagonal()
    assert matrix.sum()==307 and cm.sum()==1713
    for i,t in enumerate(tabs):
        assert np.array_equal(t.sum(0),errors) and np.array_equal(t.sum(1),matrix.sum(1-i))
    err=association(np.column_stack([errors,cm.diagonal()]))
    low,high=proportion_confint(errors,cm.sum(1),method='wilson')
    err['rates']=(errors/cm.sum(1)).tolist()
    err['wilson95']=np.column_stack([low,high]).tolist()
    err['residual_p_holm']=multipletests(2*norm.sf(abs(np.array(err['adjusted_residuals'])[:,0])),method='holm')[1].tolist()
    audits=[association(t) for t in tabs]
    for report,adjusted in zip(audits,multipletests([x['p'] for x in audits],method='holm')[1]):
        report['p_holm_two_coders']=float(adjusted)
    return dict(seed=SEED,bootstrap_and_permutation_draws=B,**agreement(matrix),error_by_sentiment=err,
                coder_by_sentiment=audits,adjudicated=False)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--sources',nargs=2,type=Path,metavar=('A','B'))
    args=parser.parse_args()
    counts=OUT/'coding_counts.json'
    with PRED.open(encoding='utf-8-sig',newline='') as f:
        pred=list(csv.DictReader(f))
    cm=np.zeros((3,3),dtype=int)
    wrong={}
    for i,r in enumerate(pred):
        cm[int(r['label']),int(r['pred'])]+=1
        if r['label']!=r['pred']:
            wrong[hashlib.sha256(f'finfe-v1:{i}'.encode()).hexdigest()[:16]]=r
    assert len(wrong)==307
    if args.sources:
        a,b=[read_coder(p,wrong) for p in args.sources]
        assert {r['coder'] for r in a.values()}.isdisjoint(r['coder'] for r in b.values())
        matrix=np.zeros((5,5),dtype=int)
        tabs=np.zeros((2,5,3),dtype=int)
        local=[]
        for i,key in enumerate(sorted(wrong),2):
            x,y=TYPES.index(a[key]['code']),TYPES.index(b[key]['code'])
            label=int(wrong[key]['label'])
            matrix[x,y]+=1
            tabs[0,x,label]+=1
            tabs[1,y,label]+=1
            local.append([i,wrong[key]['text'],TYPES[x],a[key]['reason'],TYPES[y],b[key]['reason'],key])
        agg=dict(version='v1',source_sha256=list(map(sha,args.sources)),prediction_sha256=sha(PRED),
                 types=TYPES,labels=['消极','中性','积极'],confusion=cm.tolist(),coder_matrix=matrix.tolist(),by_sentiment=tabs.tolist())
        dest=ROOT/'logs/coding'
        dest.mkdir(parents=True,exist_ok=True)
        (dest/'first_pass.json').write_text(json.dumps(local,ensure_ascii=False),encoding='utf8')
        counts.write_text(json.dumps(agg,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    agg=json.loads(counts.read_text(encoding='utf8'))
    assert agg['prediction_sha256']==sha(PRED) and agg['confusion']==cm.tolist()
    result=analyze(agg)
    (OUT/'coding_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8',newline='\n')
    print({k:v for k,v in result.items() if k not in ['error_by_sentiment','coder_by_sentiment']})
    for group in [result['error_by_sentiment'],*result['coder_by_sentiment']]:
        print({k:v for k,v in group.items() if k not in ['adjusted_residuals','nonempty_rows','shares']})

if __name__=='__main__':
    main()
