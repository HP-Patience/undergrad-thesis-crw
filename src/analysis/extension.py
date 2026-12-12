"""Reconcile saved predictions, conditional calibration and fixed confidence gates."""
import json
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import precision_recall_fscore_support,accuracy_score
from src.analysis.stats import temp_scale,softmax,ece_mce

out=Path('outputs/analysis/extension')
pred=Path('outputs/predictions')
frames={}
for suffix in ['finfe','finfe_raw']:
    frames[suffix]=pd.read_json('data/processed/'+suffix+'/test.jsonl',lines=True)
rows=[]; calibration=[]; thresholds=[]
for file in sorted(pred.glob('*.csv')):
    name=file.stem
    if '_n' in name and ('_e2' in name or name.startswith('bert-')): continue
    d=pd.read_csv(file,float_precision='round_trip',keep_default_na=False)
    test=frames['finfe_raw' if '_raw' in name else 'finfe']
    assert d.label.equals(test.label),name
    if 'text' in d: assert d.text.tolist()==test.text.tolist(),name
    else: assert np.array_equal(d.test_row,np.arange(len(test)))
    m=json.loads((Path('outputs/metrics')/(name+'.json')).read_text(encoding='utf8'))
    y=d.label.to_numpy();p=d[['p0','p1','p2']].to_numpy()
    assert np.isfinite(p).all() and (p>=0).all() and np.allclose(p.sum(1),1,atol=2e-6),name
    pr,re,f,s=precision_recall_fscore_support(y,d.pred,labels=[0,1,2],zero_division=0)
    assert abs(m['macro_f1']-f.mean())<=.000051 and abs(m['accuracy']-accuracy_score(y,d.pred))<=.000051,name
    for j in range(3): rows.append(dict(run=name,label=j,n=int(s[j]),precision=pr[j],recall=re[j],F1=f[j],macro=f.mean(),acc=accuracy_score(y,d.pred)))
    if '_lora_r16_s42' in name:
        for gate in [.7,.8,.9,.95,.99]:
            use=p.max(1)>=gate
            thresholds.append(dict(run=name,gate=gate,accepted=int(use.sum()),coverage=use.mean(),accuracy=(d.pred[use]==y[use]).mean()))
    if name.endswith('_zeroshot_hp'):
        old=pd.read_csv(pred/(name[:-3]+'.csv'))
        assert (p>0).all() and np.array_equal(p.argmax(1),d.pred)
        for floor in [0,1e-12,1e-8,1e-6]:
            z=np.log(np.clip(p,floor,1));temps=[];post=np.empty_like(p)
            for a,b in StratifiedKFold(5,shuffle=True,random_state=0).split(p,y):
                t=temp_scale(z[a],y[a]);temps.append(t);post[b]=softmax(z[b]/t)
            calibration.append(dict(model=name,floor=floor,changed=int((old.pred!=d.pred).sum()),NLL=-z[np.arange(len(d)),y].mean(),T=np.mean(temps),folds=temps,post_NLL=-np.log(post[np.arange(len(d)),y]).mean(),ECE=ece_mce(y,p)[0],post_ECE=ece_mce(y,post)[0],brier=((p-np.eye(3)[y])**2).sum(1).mean(),post_brier=((post-np.eye(3)[y])**2).sum(1).mean()))
pd.DataFrame(rows).to_csv(out/'classes.csv',index=False)
pd.DataFrame(thresholds).to_csv(out/'gates.csv',index=False)
(out/'precision.json').write_text(json.dumps(calibration,indent=2,allow_nan=False)+'\n')
print(len(rows)//3,pd.DataFrame(calibration).iloc[::4].drop(columns='folds').round(5).to_string(index=False))
