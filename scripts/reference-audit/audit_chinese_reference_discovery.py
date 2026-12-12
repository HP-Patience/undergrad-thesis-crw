"""Retrieve discovery evidence for the five Chinese bibliography entries."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from lxml import html
import json
ROOT=Path(__file__).resolve().parents[2]
refs=json.loads((ROOT/'outputs/analysis/current_review_references.json').read_text(encoding='utf-8'))
queries={1:'沉默的螺旋 媒体情绪 资产误定价 游家兴 吴静',3:'文本大数据分析在经济学和金融学中的应用 沈艳 陈赟 黄卓',29:'中国股票网络论坛的信息含量分析 段江娇',30:'基于股评的投资者情绪对股票市场的影响 部慧',31:'基于微信文本挖掘的投资者情绪与股票市场表现 石善冲'}
def fetch(item):
 i,q,engine=item
 if engine=='crossref': u='https://api.crossref.org/works?'+urlencode({'query.bibliographic':q,'rows':3})
 elif engine=='baidu': u='https://www.baidu.com/s?'+urlencode({'wd':q})
 else: u='https://www.bing.com/search?'+urlencode({'q':q,'setlang':'zh-cn'})
 try:
  req=Request(u,headers={'User-Agent':'Mozilla/5.0 (reference existence audit)'})
  with urlopen(req,timeout=30) as r: data=r.read().decode('utf-8',errors='replace')
  if engine=='crossref':
   d=json.loads(data); result=[{k:v for k,v in x.items() if k in ['title','author','DOI','URL','published','container-title','volume','issue','page']} for x in d['message']['items']]
  else:
   doc=html.fromstring(data)
   result={'text':' '.join(doc.xpath('//body//text()[not(ancestor::script) and not(ancestor::style)]'))[:25000], 'links':doc.xpath('//a/@href')[:180]}
  return {'id':i,'engine':engine,'url':u,'result':result}
 except Exception as e:return {'id':i,'engine':engine,'url':u,'error':str(e)}
items=[(i,q,e) for i,q in queries.items() for e in ['crossref','baidu','bing']]
results=[]
with ThreadPoolExecutor(max_workers=5) as pool:
 for f in as_completed([pool.submit(fetch,x) for x in items]):
  r=f.result();results.append(r)
  print(r['id'],r['engine'],json.dumps(r.get('result',r.get('error')),ensure_ascii=False)[:6500],flush=True)
(ROOT/'outputs/analysis/reference-audit-chinese-discovery.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
