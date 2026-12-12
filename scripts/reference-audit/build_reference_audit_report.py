import json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
A=ROOT/'outputs/analysis'
cn_path=A/'reference-audit-chinese.json'
cn=json.loads(cn_path.read_text(encoding='utf8'))
r=next(x for x in cn if x['id']==3)
r.update(status='existence confirmed',authors=['沈艳','陈赟','黄卓'],year=2019,
 source_urls=['https://www.nsd.pku.edu.cn/szdw/qzjs/1beaf51efd3542568b63525ee8fa3b6c.htm','https://www.nsd.pku.edu.cn/szdw/qzjs/7f1a24356c6840cf8fc8b33b6710b993.htm'],
 issues=['原刊站未能访问；本条使用两位作者在北京大学国家发展研究院官方主页中的成果清单交叉确认。'],
 evidence=['沈艳官方主页成果第51项：文本大数据分析在经济学和金融学中的应用:一个文献综述；与陈赟、黄卓合作；《经济学（季刊）》，2019年第18卷第4期:1153–1186。','黄卓官方主页主要中文发表论文亦列同题名、沈艳/陈赟、2019, Vol.18(4):1153–1186。原始上下文另存reference-audit-chinese-author-probe.json。'])
supplement={1:('游家兴','https://www.cnki.com.cn/Article/CJFDTotal-JJYJ201207009.htm'),30:('部慧',None),31:('石善冲',None)}
from urllib.parse import quote
for row in cn:
 if row['id'] not in supplement:continue
 author,wrong=supplement[row['id']]
 url='https://search.cnki.com.cn/Search/Result?author='+quote(author)
 row.setdefault('attempted_source_urls',[]).append(url)
 row.setdefault('evidence',[]).append('补检CNKI作者检索入口返回动态空壳/无可用目标题录；Google精确题名查询返回429，均未构成正面证据。')
 if wrong:
  row['attempted_source_urls'].append(wrong)
  row['evidence'].append('猜测的CNKI静态号JJYJ201207009实际对应另一篇《电子商务、银行信贷与中小企业融资》；不采用此链接或邻近文章号作为本条证据，亦不据此否定目标存在。')
cn_path.write_text(json.dumps(cn,ensure_ascii=False,indent=2),encoding='utf8')
refs=json.loads((A/'current_review_references.json').read_text(encoding='utf8'))
data=cn+json.loads((A/'reference-audit-arxiv.json').read_text(encoding='utf8'))+json.loads((A/'reference-audit-published.json').read_text(encoding='utf8'))
assert len(data)==37 and sorted(x['id'] for x in data)==list(range(1,38))
data.sort(key=lambda x:x['id']);refmap={x['id']:x['citation'] for x in refs}
for x in data:
 x['original_citation']=refmap[x['id']]
 x['existence_confirmed']=x['status'] in ['confirmed','existence confirmed']
 x['secondary_record_support']=x['id']==24
 x['audit_date']='2026-11-16'
confirmed=[x['id'] for x in data if x['existence_confirmed']]
unknown=[x['id'] for x in data if not x['existence_confirmed']]
source=ROOT/'outputs/final/文献综述_角标可跳转版_基于LoRA微调的大语言模型中文金融情感分类研究.docx'
sha=hashlib.sha256(source.read_bytes()).hexdigest()
result={'audit_date':'2026-11-16','scope':'当前文献综述角标可跳转版37条参考文献；不覆盖论文初稿、开题报告或其他历史版本','source_document':str(source),'source_sha256':sha,'confirmed_count':len(confirmed),'unconfirmed_ids':unknown,'proven_nonexistent_ids':[],'references':data}
(A/'reference-audit-consolidated.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
lines=['# 文献综述37条参考文献存在性复核报告','','核查日期：2026-11-16（Asia/Shanghai）。', '',f'结论：37条中，{len(confirmed)}条取得可读取的出版方、会议官网、arXiv、DOI登记或作者机构正面证据；[24] Holm另有OpenAlex精确题录支持，但原刊/原文及期号仍待补证；[1]、[30]、[31]本轮尚未取得足够可靠正面证据。原始来源待补证合计4条。未发现足以判定某条文献虚构/不存在的证据。','',
'“已确认存在”指能定位对应作品，不代表原引用的每个字段均完整、正文数字逐项得到全文支持，或所有预印本均已经同行评审。下文把著录缺项、版本差异、访问失败和论断证据不足分别记录。','',
'## 核查对象与方法','',f'核查对象：[当前综述可跳转版](<{source.as_posix()}>）。'.replace('>）','>)'),f'源文件SHA256：`{sha}`。本轮未修改该Word或开题报告。','',
'逐项匹配题名、作者、年份和可获取的卷期页码/文章号；优先使用会议官方记录、原刊网页、arXiv官方摘要页、出版方提交的Crossref登记和作者所在机构成果目录。Crossref全文标题检索的同名摘要、后期再版和非原文记录经过区分。没有将搜索引擎未命中、验证码、404或Crossref缺失当作论文不存在。','',
'本次目标是存在性与题录对应复核，不是37篇全文系统综述。针对明显超出摘要的信息，已列出全文核对建议，不能据此直接判正文论断错误。','',
'## 优先处理的著录与使用问题','',
'- [7] QLoRA：官方BibTeX可补卷36、10088–10115及DOI 10.52202/075280-0441。',
'- [28] Selective Classification：官方Metadata可补卷30、4878–4887。',
'- [20] Cheng：Crossref给出3(6)、2025-12-19、page/文章字段9282；当前条目省略9282。出版方摘要中的Owen-3-8B/FiOASA疑似转录错误，模型与数据集拼写应以出版PDF再核对。',
'- [4]、[10]、[25] 可分别补NeurIPS卷33、卷30和PMLR卷70。[11]可展开正式论文集名。',
'- [23] Bootstrap：原版DOI确认1993，另有1994版权/电子版本；不要把两个版本混写，也不要仅凭新版商品页直接改掉1993。原版出版地尚未由版权页复核。',
'- [6] LoRA：作者官方Microsoft/LoRA仓库已补证Edward J. Hu，现有Hu E J可保留。[27] Chow：Crossref记录作者C. Chow，本轮未单独核准中间名K。',
'- [24] Holm：OpenAlex已精确命中Sture Holm、1979、期刊6卷65–70页；原刊/扫描件访问失败且期号未核准，因此列为原始来源待补证，不能据此指为虚构。',
'- [29] 原刊中文字段存在错位：题末多“段”、作者首栏缺“段”。英文作者DUAN Jiangjiao及中文作者简介支持“段江娇”，保留原引用正确写法。',
'- [15]、[17]、[19]、[26]、[34] 的具体准确率、F1、模型名单、划分规模或训练后期校准结论，部分超出本轮官方摘要。论文存在已确认，具体论断仍需全文定位。',
'- [36] FinChina SA为实体级细粒度金融情感任务，不能把它直接当作FinFE社交文本三分类的同任务结果。','',
'## 37条速查','', '| 编号 | 作品 | 存在性 | 正面证据或限制 |','|---|---|---|---|']
for x in data:
 label='已确认' if x['existence_confirmed'] else ('二级题录支持；原始来源待补' if x['id']==24 else '本轮未证实')
 urls=x.get('source_urls',[])
 proof=f'[来源]({urls[0]})' if x['existence_confirmed'] and urls else ('[OpenAlex记录](https://api.openalex.org/works/W2121044470)，期号尚未核准' if x['id']==24 else '访问限制/未取得正面题录；详见下文')
 lines.append(f"| [{x['id']}] | {x['title'].replace('|','/')} | {label} | {proof} |")
lines+=['','## 逐条证据与处理建议','']
for x in data:
 lines += [f"### [{x['id']}] {x['title']}",'',f"- 当前引用：{x['original_citation']}",f"- 存在性：{'已取得正面证据' if x['existence_confirmed'] else '本轮未证实；不等于不存在'}。"]
 if x.get('authors'):lines.append('- 对照作者：'+'；'.join(x['authors'])+'。')
 fields=[f'{k}={x[k]}' for k in ['year','venue','volume','issue','pages','doi','isbn'] if x.get(k) is not None]
 if fields:lines.append('- 元数据：'+'；'.join(fields)+'。')
 for e in x.get('evidence',[]):
  if isinstance(e,dict):lines.append('- 证据：'+e['observed']+f" [来源]({e['url']})")
  else:lines.append('- 证据：'+e)
 for u in x.get('source_urls',[]):lines.append(('- 正面记录：' if x['existence_confirmed'] else '- 访问尝试（未取得正面证据）：')+f'[{u}]({u})')
 for u in x.get('attempted_source_urls',[]):lines.append(f'- 补检入口（非正面确认证据）：[{u}]({u})')
 for issue in x.get('issues',[]):lines.append('- 注意/建议：'+issue)
 lines.append('')
lines+=['## 尚待补证与复核界限','', '本轮未证实条目：'+ '、'.join(f'[{i}] {refmap[i]}' for i in unknown)+'。','',
'这些条目应在正式提交前取得原刊目录、原文首页、数据库完整题录或作者机构成果清单。当前不能作为“37条全部已核实”的依据，也不应未经证据删为“虚假文献”。本报告不自动改动Word或增删编号。','',
'检索边界：Google/DuckDuckGo/百度学术出现验证码，Bing有无关结果；部分中文原刊站连接失败或人机验证。OpenAlex中文题名零匹配不是否定证据。系统工程期刊DOI样式推测只得到Handle URL记录，未读到题名作者，未据此确认[31]或向文献中添加该推测DOI。','',
'可追溯数据：[逐条JSON](reference-audit-consolidated.json)；[原始引用清单](current_review_references.json)；[英文预印本证据](reference-audit-arxiv.json)；[正式发表记录证据](reference-audit-published.json)；[中文证据](reference-audit-chinese.json)。','']
report=A/'文献真实性逐条复核报告.md'
report.write_text('\n'.join(lines),encoding='utf8')
assert hashlib.sha256(source.read_bytes()).hexdigest()==sha
print(json.dumps({'confirmed':len(confirmed),'unconfirmed':unknown,'report':str(report),'source_sha256':sha},ensure_ascii=False))
