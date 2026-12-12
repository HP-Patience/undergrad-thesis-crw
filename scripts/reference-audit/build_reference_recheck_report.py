import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / 'outputs' / 'analysis'
old_path = A / 'reference-audit-consolidated.json'
old_bytes = old_path.read_bytes()
data = json.loads(old_bytes)
source = Path(data['source_document'])
if not source.is_absolute(): source = ROOT / source
assert hashlib.sha256(source.read_bytes()).hexdigest() == data['source_sha256'], 'Source Word changed since initial audit; re-establish scope'
rows = {r['id']: r for r in data['references']}
assert sorted(rows) == list(range(1, 38))
for i in (1, 30, 31):
    r = rows[i]
    r['prior_audit'] = {k: r.get(k) for k in ('status', 'issues', 'source_urls')}
    r['recheck_date'] = '2026-11-16'

r = rows[1]
r.update(status='title existence supported; bibliographic identity partially verified', existence_confirmed=False,
         title_existence_supported=True, original_citation_fully_verified=False,
         source_urls=['https://skc.xmu.edu.cn/info/1017/1691.htm'],
         secondary_source_urls=['https://max.book118.com/html/2017/0728/124795566.shtm', 'https://www.sohu.com/a/209054835_611203'],
         issues=['厦大官方获奖成果表列同题论文，获奖者为游家兴、王静；该栏非原刊作者栏。现引文及转载正文写吴静，异文未解决，不据此改名。', '2012年第7期和经济研究得到第三方转载支持，47卷与141–152页未由可读原始题录完整核准。'],
         recheck_report='reference-audit-recheck-01.md')
r['evidence'].append({'url':r['source_urls'][0], 'source_type':'university official awards register', 'accessed':'2026-11-16', 'observed':'福建省第十届社会科学优秀成果奖一览表第4项：游家兴、王静；沉默的螺旋：媒体情绪与资产误定价；论文；一等奖；管理学院。未提供期刊卷期页码。'})

r = rows[30]
r.update(status='confirmed', existence_confirmed=True, original_citation_fully_verified=True,
         authors=['部慧','解峥','李佳鸿','吴俊杰'], year=2018, venue='管理科学学报', volume='21', issue='4', pages='86-101',
         source_urls=['https://sem.buaa.edu.cn/info/1131/12421.htm', 'https://lib.imac.edu.cn/html-lib/hxqk/20190315/2367.shtml'],
         issues=['未取得原刊全文；本轮确认存在和书目字段，不代表研究论断已全文核验。'], recheck_report='reference-audit-recheck-30.md')
r['evidence'].extend([
    {'url':r['source_urls'][0], 'source_type':'author institutional publications list', 'accessed':'2026-11-16', 'observed':'部慧, 解峥, 李佳鸿, 吴俊杰*. 基于股评的投资者情绪对股票市场的影响[J]. 管理科学学报, 2018, 21(4): 86-101.；代表性论文栏，题名/作者/年卷期页码全部匹配。'},
    {'url':r['source_urls'][1], 'source_type':'university library issue contents', 'accessed':'2026-11-16', 'observed':'2018年第四期目录第5条列目标题名及部慧、解峥、李佳鸿等；未列页码。'}])

r = rows[31]
r.update(status='unconfirmed', existence_confirmed=False, original_citation_fully_verified=False,
         issues=['二次补查仍未得到目标作者、题名与刊期页码匹配的可靠正面题录；未命中不等于不存在。', '候选DOI仅获得解析URL，未核验题名作者，不能添加为已确认DOI。'], recheck_report='三条中文文献二次补查报告.md')
r['evidence'].append('二次补查：期刊入口人机验证、万方与中文DOI仅动态外壳；Crossref/OpenAlex无匹配；部慧和吴俊杰精选成果列表未列该题，不能据此推断作者归属或不存在。AIS的2019微信研究作者/会议不同，排除混用。')

confirmed = [i for i,r in rows.items() if r['existence_confirmed']]
data.update(audit_round=2, previous_audit='reference-audit-consolidated.json', confirmed_count=len(confirmed),
            unconfirmed_ids=[i for i,r in rows.items() if not r['existence_confirmed']],
            partial_title_confirmed_ids=[1], secondary_record_support_ids=[24], no_reliable_positive_record_ids=[31],
            supplemental_report='三条中文文献二次补查报告.md',
            counts={'corresponding_work_primary_confirmed':len(confirmed), 'title_supported_bibliography_partial':1, 'secondary_only':1, 'unconfirmed':1})
assert len(confirmed) == 34
assert sum(data['counts'].values()) == 37
assert data['unconfirmed_ids'] == [1,24,31]
assert old_path.read_bytes() == old_bytes
assert hashlib.sha256(source.read_bytes()).hexdigest() == data['source_sha256']
out = A / 'reference-audit-consolidated-recheck.json'
out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
assert len(json.loads(out.read_text(encoding='utf-8'))['references']) == 37
report = A / '三条中文文献二次补查报告.md'
assert report.is_file() and all(t in report.read_text(encoding='utf-8') for t in ['34 条','[1]','[30]','[31]','王静','吴静'])
print(json.dumps({'counts':data['counts'],'unconfirmed_ids':data['unconfirmed_ids'],'source_unchanged':True,'first_audit_unchanged':True,'source_sha256':data['source_sha256'],'new_data':str(out),'report':str(report)}, ensure_ascii=False))
