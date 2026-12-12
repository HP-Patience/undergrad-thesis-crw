import json,re
from pathlib import Path
from urllib.request import urlopen,Request
from concurrent.futures import ThreadPoolExecutor
from lxml import html
ROOT=Path(__file__).resolve().parents[2]
out=ROOT/'outputs/analysis'
urls=['https://d.wanfangdata.com.cn/periodical/xtgcllysj201806004','https://d.wanfangdata.com.cn/periodical/xtgcllysj201806003','https://sysengi.cjoe.ac.cn/CN/Y2018/V38/I6/1404','http://www.chinadoi.cn/portal/mr.action?doi=10.12011%2F1000-6788(2018)06-1404-09','https://qikan.cqvip.com/Qikan/Article/Detail?id=675459916']
def run(pair):
 i,u=pair
 try:
  r=urlopen(Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=22);raw=r.read();enc='utf8'
  encm=re.search(br'charset=[\"\x27]?([a-zA-Z0-9_-]+)',raw[:8000])
  if encm:enc=encm[1].decode()
  s=raw.decode(enc,errors='replace');d=html.fromstring(s)
  (out/f'recheck31-probe-{i}.html').write_text(s,encoding='utf8')
  text=' '.join(t.strip() for t in d.xpath('//text()[not(ancestor::script) and not(ancestor::style)]') if t.strip())
  return {'url':u,'resolved':r.url,'status':r.status,'metas':d.xpath('//meta/@content'),'title':d.xpath('//title/text()'),'scripts':d.xpath('//script[@src]/@src'),'text_tail':text[-18000:],'state_hits':[s[max(0,m.start()-160):m.start()+1400] for m in re.finditer('1404|石善冲|微信|__NUXT__|__NEXT_DATA__|detailPage|periodicalId',s)][:20]}
 except Exception as e:return {'url':u,'error':str(e)}
with ThreadPoolExecutor(max_workers=3) as p:results=list(p.map(run,enumerate(urls)))
(out/'reference-audit-recheck31-probes.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
for r in results:
 print(json.dumps(r,ensure_ascii=False)[:23000],flush=True)
