"""Run sequentially from repo root. No raw text in new public outputs."""
import hashlib, json, os, subprocess, sys, time
from pathlib import Path

OUT = Path('outputs/analysis/extension')
OUT.mkdir(parents=True,exist_ok=True)

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def jobs():
    for model in ['Qwen3-8B','Qwen2.5-7B-Instruct','glm-4-9b-chat-hf']:
        yield model+'_zeroshot_hp', ['src.llm.run_llm','--model','models/'+model,'--mode','zeroshot','--tag','_hp']
    for n in (100,250,500,1000,2000,4000):
        for s in (42,43,44):
            yield f'bert-base-chinese_n{n}_s{s}', ['src.baselines.bert','--model','google-bert/bert-base-chinese','--seeds',str(s),'--train-size',str(n)]
        for s in (42,43,44):
            yield f'Qwen3-8B_lora_r16_n{n}_s{s}_e2', ['src.llm.run_llm','--model','models/Qwen3-8B','--mode','lora','--seed',str(s),'--train-size',str(n),'--epochs','2','--save-adapter','--tag','_e2']

def execute(name,args):
    rec=OUT/(name+'.json')
    pred=Path('outputs/predictions')/(name+'.csv')
    metric=Path('outputs/metrics')/(name+'.json')
    if rec.exists() and json.loads(rec.read_text())['exit']==0:
        for path,h in json.loads(rec.read_text())['sha256'].items():
            if sha(Path(path))!=h: raise ValueError(path)
        return 0
    if pred.exists() or metric.exists(): raise FileExistsError(name)
    logdir=Path('logs/extension'); logdir.mkdir(parents=True,exist_ok=True)
    log=logdir/f'{name}-{time.time_ns()}.log'
    cmd=['-u','-m',*args]
    meta=dict(command=['python',*cmd],source=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),start=time.time(),log=log.as_posix())
    print(name,flush=True)
    env=dict(os.environ,PYTHONUTF8='1',FINFE_INDEX_ONLY='1',HF_HUB_OFFLINE='1',HF_HUB_DISABLE_PROGRESS_BARS='1',FINFE_DIR='data/processed/finfe')
    with log.open('xb') as f:
        meta['exit']=subprocess.call([sys.executable,*cmd],stdout=f,stderr=subprocess.STDOUT,env=env)
    meta['finish']=time.time()
    meta['sha256']={p.as_posix():sha(p) for p in [pred,metric,log,*sorted((Path('outputs/checkpoints')/name).glob('*'))] if p.is_file()}
    meta['summary']=[l for l in log.read_text(encoding='utf8',errors='replace').splitlines() if l.startswith(('  epoch','base_parameters','  可训练','{"model":','[bert-base-chinese seed='))]
    if rec.exists(): rec.rename(rec.with_suffix('.'+str(time.time_ns())+'.failed.json'))
    rec.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    return meta['exit']

if __name__=='__main__':
    failed=[]
    for name,args in jobs():
        if execute(name,args): failed.append(name)
        if len(failed)>=3: break
    if failed: sys.exit(str(failed))
