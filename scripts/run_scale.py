"""Second GPU stage, executed only after the paired learning-curve queue exits."""
from run_extension import OUT, execute, sha
from pathlib import Path
import json,sys,subprocess

subprocess.run([sys.executable,'-m','src.analysis.sample_size'],check=True)
if json.loads((OUT.parent/'sample_size_repeated.json').read_text())['missing']:
    sys.exit('Missing learning-curve runs, inspect records')
results=[]
for size in ['1.7B','4B','8B']:
    model='Qwen3-'+size
    name=model+'_lora_r16_4bit_s42'
    if size!='8B':
        folder=Path('outputs/checkpoints/base')/model
        for item in json.loads((Path('configs')/(model+'.json')).read_text()):
            if sha(folder/item['Path'])!=item['Sha256']:raise ValueError(item['Path'])
        args=['src.llm.run_llm','--model',folder.as_posix(),'--mode','lora','--seed','42','--epochs','2','--load-4bit','--save-adapter']
        if execute(name,args):sys.exit(name)
    m=json.loads((Path('outputs/metrics')/(name+'.json')).read_text(encoding='utf8'))
    assert m['rank']==16 and m['epochs']==2 and m['load_4bit'] and m['train_size']==8802
    results.append(m)
    (OUT/'scale.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf8')
