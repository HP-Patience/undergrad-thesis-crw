import urllib.request,json,concurrent.futures,re
from urllib.parse import urljoin
from pathlib import Path
urls=['https://www.nsd.pku.edu.cn/szdw/qzjs/1beaf51efd3542568b63525ee8fa3b6c.htm','https://www.nsd.pku.edu.cn/szdw/qzjs/7f1a24356c6840cf8fc8b33b6710b993.htm']
def run(u):
 try:
  with urllib.request.urlopen(u,timeout=18) as r:
   raw=r.read();text=raw.decode('gb18030',errors='replace') if b'gb2312' in raw.lower() or b'gbk' in raw.lower() else raw.decode('utf-8',errors='replace'); final=r.url;status=r.status
  plain=re.sub('<[^>]+>',' ',text)
  hits=[plain[max(0,m.start()-180):m.end()+400] for m in re.finditer('文本大数据|1153|沈艳|黄卓',plain)]
  links=[{'text':re.sub('<[^>]+>',' ',a),'url':urljoin(final,h)} for h,a in re.findall(r'<a[^>]+href=[\"\']([^\"\']+)[\"\'][^>]*>(.*?)</a>',text,re.S|re.I) if '沈艳' in a or '黄卓' in a]
  out={'url':u,'final_url':final,'status':status,'text':plain[:500],'hits':hits,'links':links}
  return out
 except Exception as e:return {'url':u,'error':str(e)}
res=list(concurrent.futures.ThreadPoolExecutor(max_workers=5).map(run,urls))
(Path(__file__).resolve().parents[2]/'outputs/analysis/reference-audit-chinese-author-probe.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')
for x in res:print(json.dumps(x,ensure_ascii=False))
