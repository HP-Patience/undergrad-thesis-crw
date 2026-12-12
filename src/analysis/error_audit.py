"""Prepare a blinded worksheet, and separately audit automatic surface features."""
from pathlib import Path
import hashlib, json, re
import pandas as pd
import numpy as np
from scipy.stats import chi2_contingency
from scipy.stats.contingency import expected_freq

out=Path('outputs/analysis/extension')
d=pd.read_csv('outputs/predictions/Qwen3-8B_lora_r16_s42.csv',keep_default_na=False)
d=d[d.label!=d.pred].copy()
assert len(d)==307
d['id']=[hashlib.sha256(f'finfe-v1:{i}'.encode()).hexdigest()[:16] for i in d.index]
d=d.sort_values('id')
private=Path('logs/coding');private.mkdir(exist_ok=True,parents=True)
if not (private/'blind.csv').exists():
    d[['id','text']].assign(code='',coder='',version='v1',reason='',reviewer='',review='',final='').to_csv(private/'blind.csv',encoding='utf-8-sig',index=False)
rules={'否定词':'不|没|未|无|别|莫|非|难以','交易术语':'涨停|跌停|套牢|割肉|清仓|建仓|减仓|加仓|抄底|补仓|停牌|复牌|主力|庄家|市盈率|分红|除权|利空|利好|放量|缩量|做空|做多|解套'}
d['surface']=[next((k for k,v in rules.items() if re.search(v,t)),'其余') for t in d.text]
d[['id','surface','label','pred']].to_csv(out/'surface.csv',index=False)

def test(feature):
    tab=pd.crosstab(feature,d.label)
    stat,p,df,expected=chi2_contingency(tab,correction=False)
    method='Pearson'
    if expected.min()<5:
        method='conditional permutation 50000; seed 20261212'
        rng=np.random.default_rng(20261212);x=pd.Categorical(feature,categories=tab.index).codes*3
        count=0
        for _ in range(50000):
            obs=np.bincount(x+rng.permutation(d.label),minlength=tab.size).reshape(tab.shape)
            count+=(((obs-expected)**2/expected).sum()>=stat-1e-12)
        p=(count+1)/50001
    return dict(table=tab.to_dict('index'),proportion=feature.value_counts(normalize=True).to_dict(),expected_min=float(expected.min()),chi2=float(stat),df=int(df),p=float(p),method=method,V=float(np.sqrt(stat/(len(d)*min(np.array(tab.shape)-1)))))
res=dict(rules=rules,surface=test(d.surface))
manual=private/'adjudicated.csv'
if manual.exists():
    f=pd.read_csv(manual,dtype=str,keep_default_na=False).set_index('id',verify_integrity=True)
    assert set(f.index)==set(d.id) and (f.version=='v1').all()
    assert (f[['coder','code','reason','reviewer','review','final']].apply(lambda c:c.str.strip())!='').all().all()
    assert (f.coder!=f.reviewer).all() and f.final.isin(['反讽','否定','专业术语','中性模糊','其他']).all()
    assert d.id.map(f.text).equals(d.text)
    res['manual']=test(d.id.map(f.final))
(out/'error_test.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')
print(res['surface'])
