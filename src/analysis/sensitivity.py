"""Sensitivity analyses on frozen predictions. No re-fitting of classifiers."""
import json, hashlib, unicodedata, itertools
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import f1_score
from scipy.stats import f as fdist
from src.analysis.sample_size import OUT,MODELS,SIZES,SEEDS

out=OUT/'extension'
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def audit(public_only=False):
    count=0;checks=0
    for file in sorted(out.glob('*.json')):
        r=json.loads(file.read_text(encoding='utf8'))
        if not isinstance(r,dict) or 'command' not in r:continue
        assert r['exit']==0 and r['finish']>r['start'],file
        count+=1
        for path,h in r['sha256'].items():
            if public_only and path.startswith(('logs/','outputs/checkpoints/')):continue
            assert h==digest(Path(path)),path
            checks+=1
    assert count==41
    print('runs, files verified:',count,checks)
    return checks

def main():
    import sys
    public='--public-only' in sys.argv
    checks=audit(public)
    data=Path('data/processed/finfe')
    for line in Path('configs/assets-sha256.txt').read_text().splitlines():
        h,path=line.split('  ')
        if path.startswith('data/') or not public:assert digest(Path(path))==h,path
    result={}
    for k in ['train','eval']:
        raw=json.loads(Path('data/raw/finfe/'+k+'_list.json').read_text(encoding='utf8'))
        texts=[s.strip() for s,l in raw];z=[unicodedata.normalize('NFKC',s).strip() for s,l in raw]
        result[k]=dict(changed=sum(s!=t for s,t in zip(texts,z)),distinct_before=len(set(texts)),distinct_after=len(set(z)))
    tr,va,te=[pd.read_json(data/(k+'.jsonl'),lines=True) for k in ['train','val','test']]
    result['sizes']=list(map(len,[tr,va,te]));result['overlaps']=[len(set(a.text)&set(b.text)) for a,b in itertools.combinations([tr,va,te],2)]
    assert result==json.loads((out/'normalization.json').read_text())
    dev=pd.concat([tr,va]);vec=TfidfVectorizer(analyzer='char',ngram_range=(2,3),lowercase=False)
    x=vec.fit_transform(dev.text);b=vec.transform(te.text)
    sim=(b@x.T).max(axis=1).toarray().ravel();y=te.label.values
    curves=pd.read_csv(OUT/'sample_size_repeated.csv');s=json.loads((OUT/'sample_size_repeated.json').read_text())
    assert not s['missing'] and len(curves)==42
    result={'near':{},'power':{},'seeds':{},'interaction':{},'unseen_ngrams':int((b.getnnz(axis=1)==0).sum())}
    for model in ['chinese-roberta-wwm-ext','Qwen3-8B_lora_r16','Qwen2.5-7B-Instruct_lora_r16','glm-4-9b-chat-hf_lora_r16']:
        p=np.stack([pd.read_csv(f'outputs/predictions/{model}_s{i}.csv').pred.values for i in SEEDS])
        result['near'][model]={}
        for gate in [0.7,0.8,0.9,1.1]:
            take=sim<gate;values=[f1_score(y[take],q[take],average='macro') for q in p]
            result['near'][model][str(gate)]=dict(n=int(take.sum()),scores=values,mean=float(np.mean(values)))
    for seed in SEEDS:
        result['seeds'][seed]={}
        for n in SIZES:
            rows=tr.sample(n,random_state=seed) if n<len(tr) else tr
            result['seeds'][seed][n]={'counts':rows.label.value_counts().sort_index().tolist(),'ordered_row_sha256':hashlib.sha256(rows.index.to_numpy(dtype='<i8').tobytes()).hexdigest()}
    for model in MODELS:
        f=curves[curves.model==model].groupby('n').macro_f1.mean().loc[SIZES].values
        slope,intercept=np.polyfit(np.log(SIZES),np.log(1-f),1)
        fit=1-np.exp(intercept)*np.power(SIZES,slope)
        result['power'][model]={'A':float(np.exp(intercept)),'beta':float(-slope),'rmse':float(np.mean((f-fit)**2)**.5)}
    for key,row in s['anova'].items():
        v,a,c=row['F Value'],row['Num DF'],row['Den DF']
        result['interaction'][key]={'partial_eta_sq':v*a/(v*a+c),'lower_bound_p':float(fdist.sf(v,1,2))}
    (out/'sensitivity.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(result['interaction'],result['power'])
    for model,v in result['near'].items():print(model,[(k,x['n'],round(x['mean'],4)) for k,x in v.items()])
    if not public:
        (out/'local_checks.json').write_text(json.dumps(dict(successful_runs=41,checked_run_files=checks,adapters=20,assets=70),indent=2))

if __name__=='__main__':main()
