"""Download matched Qwen3 base checkpoints locally; verify upstream checksums."""
import hashlib, json, requests, concurrent.futures
from pathlib import Path

def fetch(item):
    name,f=item
    dest=Path('outputs/checkpoints/base')/name/f['Path']
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():
        with dest.open('rb') as fh:
            assert hashlib.file_digest(fh,'sha256').hexdigest()==f['Sha256']
        return
    tmp=dest.with_suffix(dest.suffix+'.part')
    url=f"https://www.modelscope.cn/models/Qwen/{name}/resolve/master/{f['Path']}"
    for i in range(3):
        try:
            h=hashlib.sha256()
            with requests.get(url,stream=True,timeout=60) as r:
                r.raise_for_status()
                with tmp.open('wb') as fh:
                    for chunk in r.iter_content(1024*1024):
                        h.update(chunk);fh.write(chunk)
            if h.hexdigest()!=f['Sha256']: raise ValueError(dest)
            tmp.rename(dest);print(dest,flush=True);return
        except Exception as e: print(type(e).__name__,dest,flush=True)
    raise RuntimeError(dest)

if __name__=='__main__':
    queue=[]
    for name in ['Qwen3-1.7B','Qwen3-4B']:
        p=Path('configs')/(name+'.json')
        if not p.exists():
            files=requests.get(f'https://www.modelscope.cn/api/v1/models/Qwen/{name}/repo/files?Revision=master&Recursive=true',timeout=30).json()['Data']['Files']
            p.write_text(json.dumps([{k:x[k] for k in ['Path','Sha256','Size','Revision']} for x in files if x['Type']=='blob' and '/' not in x['Path']],indent=2))
        queue.extend((name,f) for f in json.loads(p.read_text()))
    with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(fetch,queue))
