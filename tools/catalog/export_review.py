"""Export traceable assessments and the pre/post-amendment texts from the packaged catalog."""
from contextlib import closing
from collections import Counter
import csv
import json
import re
import sqlite3
from catalog import OUT, QA, dump, load, require, sha
from export_uses import ATTRIBUTION


def write(name, header, rows):
    with (QA/name).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(header.split('|'))
        for row in rows:
            writer.writerow(["'"+s if re.match(r'^[=+@\-\t\r]',s) else s for s in (str(x or '') for x in row)])


def export():
    meta=json.loads((OUT/'manifest.json').read_text())
    require(sha((OUT/'catalog.db').read_bytes())==meta['sha256'],'Manifest')
    with closing(sqlite3.connect((OUT/'catalog.db').as_uri()+'?mode=ro',uri=True)) as db:
        with closing(sqlite3.connect(':memory:')) as copy:
            from edition import check_edition
            db.backup(copy)
            check_edition(copy)
        db.row_factory=sqlite3.Row
        db_meta=dict(db.execute('SELECT key,value FROM catalog_meta'))
        require(db_meta['content_version']==meta['content_version'],'Edition mismatch')
        assessments=[]
        for m in load('identities'):
            row,=db.execute("""SELECT a.name_zh,u.explanation_zh,u.food_example_zh,c.topic,c.evidence_grade,
                c.claim_zh,c.reason_zh,c.study_type,c.population,c.exposure,c.limitations,c.reviewer,
                ad.status,ad.high_decimal,ad.unit,ad.chemical_basis,ad.assessment_date,
                s.published_date,s.document_version,r.locator,s.url,s.sha256
                FROM food_use u JOIN additive a ON a.id=u.additive_id JOIN evidence_claim c ON c.additive_id=a.id
                JOIN evidence_reference r ON r.claim_id=c.id JOIN source s ON s.id=r.source_id
                LEFT JOIN adi_assessment ad ON ad.additive_id=a.id AND ad.source_id=s.id WHERE u.id=?""",(m['position'],))
            require(row['name_zh']==m['name'] and row['document_version'].endswith('.'+m['paper']),'Assessment link')
            assessments.append([m['position'],m['name'],'E '+m['e'],'INS '+m['ins'] if m['ins'] else '',
                                *list(row)[1:],db_meta['source_cutoff'],ATTRIBUTION,'https://data.gov.tw/license'])
        require(len(assessments)==73,'Reading coverage')
        write('assessments.csv','食藥署資料列|中文品名|EU|INS|作用|食品或製程例子（非准用判定）|主題|本專案證據分級|該次評估摘錄|分級理由|研究種類|族群|暴露|限制|核對方式|ADI 狀態（空白為未收錄）|ADI 上值|單位|化學基準|通過日|刊登日|DOI|定位|全文|XML SHA256|查核日|資料集顯名|授權網址',assessments)
        changes=json.loads(db_meta['tw_changes'])['entries']
        require(sha(db_meta['tw_changes'].encode())==meta['amendment_sha256'],'Amendment digest')
        dates=Counter(r['date'] for r in changes)
        require(dates=={'2025-05-07':13,'2027-07-01':37},'Effective dates')
        write('amendment-dates.csv','附表一|品名|主要修正施行日|修正前（至主要修正施行前一日）|例外（2025-05-07 起）|修正後（主要修正施行日起）|兩版共通|原文定位|理由|法源',
              [[r.get(k) for k in ('key','label','date','before','early','after','common','place','reason')]
              +[load('edition-sources')['links']['law']['url']] for r in changes])
        counts=dict(db.execute('SELECT scheme,count(*) FROM additive_identifier GROUP BY scheme'))
        adi=dict(db.execute('SELECT status,count(*) FROM adi_assessment GROUP BY status'))
        summary=dict(original_rows=804,document_checked=804,excluded=0,distinct_entries=730,merged_rows=74,
                     source_cutoff=meta['source_cutoff'],content_version=meta['content_version'],conditions=804,
                     rule_status=dict(unknown=804),rule_scope='附表一原始文字，不以整列判定個別食品',
                     amendment_dates=dates,split_dates=sum(bool(r.get('early')) for r in changes),
                     common_target=50,uses_with_dated_assessments=len(assessments),independent_signoff=False,
                     identifiers=counts,adi=adi,source_count=len(meta['sources']),unassessed=730-len(assessments))
        dump(QA/'coverage.json',summary)
        dump(QA/'validation.json',dict(status='BLOCKED',asset_written=True,integrity_check='ok',foreign_key_errors=0,
             fts_rows=730,sidecars=[],**meta))
        dump(QA/'sources.json',dict(registry=load('registry'),snapshots=meta['sources']))
        print(summary)


if __name__=='__main__':
    export()
