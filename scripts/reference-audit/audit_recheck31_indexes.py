from urllib.request import Request,urlopen
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
base=Path(__file__).resolve().parents[2]/'outputs/analysis'
qs=[('openalex','WeChat investor sentiment stock'),('openalex','WeChat text mining stock market performance'),('crossref','WeChat investor sentiment stock 1404 1412'),('crossref','Shi Shanchong investor sentiment'),('openalex','微信 文本挖掘 投资者 情绪')]
def go(x):
 typ,q=x
 u=('https://api.openalex.org/works?'+urlencode({'search':q,'per-page':12}) if typ=='openalex' else 'https://api.crossref.org/works?'+urlencode({'query.bibliographic':q,'rows':8}))
 try:
  d=json.load(urlopen(Request(u,headers={'User-Agent':'ReferenceVerification/1.0'}),timeout=25));items=d.get('results',[]) if typ=='openalex' else d['message']['items']
  out=[]
  for z in items:
   if typ=='openalex':
    out.append({'id':z['id'],'title':z['title'],'year':z['publication_year'],'doi':z.get('doi'),'authors':[a['author']['display_name'] for a in z.get('authorships',[])],'biblio':z.get('biblio'),'url':z.get('primary_location')})
   else:out.append({k:z.get(k) for k in ['title','author','published','DOI','page','volume','issue','container-title']})
  return {'query':q,'url':u,'results':out}
 except Exception as e:return {'query':q,'url':u,'error':str(e)}
with ThreadPoolExecutor(max_workers=3) as p:r=list(p.map(go,qs))
(base/'reference-audit-recheck31-indexes.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
for x in r:
 print(x['query'],x.get('error',''))
 for z in x.get('results',[]):print(json.dumps(z,ensure_ascii=False))
