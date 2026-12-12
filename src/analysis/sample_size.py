"""Fixed test rows; repeated-measures inference conditional on three seed blocks."""
from pathlib import Path
import json, hashlib
import numpy as np
import pandas as pd
from scipy.stats import ttest_rel
from sklearn.metrics import f1_score
from statsmodels.stats.anova import AnovaRM
from statsmodels.stats.multitest import multipletests
from matplotlib import pyplot as plt

OUT=Path('outputs/analysis')
SIZES=[100,250,500,1000,2000,4000,8802]
SEEDS=[42,43,44]
MODELS=['bert-base-chinese','Qwen3-8B_lora_r16']

def scores(c):
    diag=np.diagonal(c,axis1=-2,axis2=-1)
    return (2*diag/(c.sum(-1)+c.sum(-2))).mean(-1)

def main():
    test=pd.read_json('data/processed/finfe/test.jsonl',lines=True)
    y=test.label.to_numpy()
    runs=[];missing=[];pairs=[]
    for n in SIZES:
        for seed in SEEDS:
            for model in MODELS:
                suffix='' if n==8802 else f'_n{n}'
                tag='_e2' if model==MODELS[1] and n<8802 else ''
                name=f'{model}{suffix}_s{seed}{tag}'
                p=Path('outputs/predictions')/(name+'.csv');m=Path('outputs/metrics')/(name+'.json')
                if n<8802:
                    log=OUT/'extension'/(name+'.json')
                    if not log.exists():missing.append(name);continue
                    meta=json.loads(log.read_text(encoding='utf8'))
                    assert meta['exit']==0 and '--train-size' in meta['command']
                    for file in [p,m]:assert hashlib.sha256(file.read_bytes()).hexdigest()==meta['sha256'][file.as_posix()]
                    if tag:assert '--save-adapter' in meta['command'] and any(x.endswith('adapter_model.safetensors') for x in meta['sha256'])
                d=pd.read_csv(p,keep_default_na=False);cfg=json.loads(m.read_text(encoding='utf8'))
                assert cfg['seed']==seed and cfg.get('train_size',8802)==n
                if model==MODELS[1]:assert cfg['epochs']==2 and cfg['rank']==16 and not cfg['load_4bit']
                assert d.label.equals(test.label) and (d.text.equals(test.text) if 'text' in d else np.array_equal(d.test_row,np.arange(len(y))))
                f=f1_score(y,d.pred,average='macro');acc=(y==d.pred).mean()
                assert abs(f-cfg['macro_f1'])<.000051 and abs(acc-cfg['accuracy'])<.000051
                runs.append(dict(name=name,model=model,seed=seed,n=n,macro_f1=f,accuracy=acc))
                pairs.append(3*y+d.pred.to_numpy())
    table=pd.DataFrame(runs);table.to_csv(OUT/'sample_size_repeated.csv',index=False)
    summary=table.groupby(['model','n']).macro_f1.agg(['count','mean','std']).reset_index()
    result=dict(missing=missing,summary=json.loads(summary.to_json(orient='records',double_precision=15)))
    def save(): (OUT/'sample_size_repeated.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    save();print(summary.to_string(index=False),flush=True)
    if missing: return
    model=AnovaRM(table,'macro_f1','seed',within=['model','n']).fit()
    result['anova']=model.anova_table.to_dict('index')
    f=table.macro_f1.to_numpy().reshape(7,3,2)
    p=ttest_rel(f[:,:,1],f[:,:,0],axis=1).pvalue
    result['paired_seed_p']=p.tolist();result['holm']=multipletests(p,method='holm')[1].tolist()
    # Resample the same test rows across all runs; seed set is held fixed.
    rng=np.random.default_rng(20261212);z=np.array(pairs);B=10000;diff=[]
    for _ in range(B//100):
        idx=rng.integers(len(y),size=(100,len(y)))
        offsets=np.arange(100)[:,None]*9
        cm=np.stack([np.bincount((row[idx]+offsets).ravel(),minlength=900).reshape(100,3,3) for row in z])
        vals=scores(cm).reshape(7,3,2,100).mean(axis=1)
        diff.append(vals[:,1]-vals[:,0])
    diff=np.concatenate(diff,axis=1)
    lo,hi=np.quantile(diff,[.025/7,1-.025/7],axis=1)
    result.update(B=B,seed=20261212,sizes=SIZES,lower=lo.tolist(),upper=hi.tolist(),difference=(f[:,:,1]-f[:,:,0]).mean(1).tolist())
    # Last contiguous positive prefix; no interpolation outside the experimental grid.
    k=next((j for j,x in enumerate(lo) if x<=0),len(lo))
    result['first_loss_bracket']=SIZES[k-1:k+1] if 0<k<len(lo) else None
    result['later_recovery']=bool((lo[k:]>0).any())
    save()
    fig,ax=plt.subplots(figsize=(7,4.2),layout='constrained')
    for i,label in enumerate(['BERT','Qwen3-8B LoRA']):
        ax.errorbar(SIZES,f[:,:,i].mean(1),yerr=f[:,:,i].std(1,ddof=1),fmt='o-' if i else 's--',label=label,capsize=4)
    ax.set(xscale='log',xlabel='Training examples',ylabel='Macro-F1 (mean ± SD)');ax.set_xticks(SIZES,labels=SIZES);ax.legend();ax.grid(axis='y',alpha=.25)
    fig.savefig(OUT/'sample_size_repeated.png',dpi=300)

if __name__=='__main__':main()
