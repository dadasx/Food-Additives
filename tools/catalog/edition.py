"""Build the pinned V1 document edition. Publication is a separate gate."""
import argparse
from collections import defaultdict, Counter
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
import annex_review
import law
import opinions
import preview
import use_guide
from catalog import ROOT, CUR, OUT, QA, dump, insert, load, norm, parse, rebuild, require, schema, sha, validate

BLOCKERS = ['TW_EFFECTIVE_SCOPE_REVIEW', 'INDEPENDENT_CONTENT_REVIEW', 'PHYSICAL_DEVICE_ACCEPTANCE',
            'OWNER_RELEASE_SIGNATURE']
COPY = '著作權法第 9 條第 1、2 款 · 法規及公文'
FACTS = '僅整理可核對的事實與定位，原作權利及授權依各文件所載。'
EDITION = 'L0040084 · 2025-05-07 修正'


def documents(profile):
    links = profile['links']
    annexes = {file['source_id']:profile['law'][key] for key,file in law.FILES.items()}
    for s in preview.sources():
        sid = s['id']
        if sid == 1:
            require(links['od']['sha256']==s['sha256'],'Unexpected CSV')
            s.update(links['od'], document_version='InfoId 61 · 未標版號')
        elif sid in annexes:
            require(annexes[sid]['sha256']==s['sha256'],'Annex mismatch')
            s.update(annexes[sid],authority='全國法規資料庫',license_note=COPY,document_version=EDITION)
        elif sid == 300:
            s.update(links['law'],authority='全國法規資料庫',published_date='2025-05-07',
                     license_note=COPY,document_kind='法規全文 HTML')
        elif sid in (301,302,303):
            s.update(license_note=COPY,url=links['history']['url'])
        elif sid == 405:
            require(sha((CUR/'use-odors.json').read_bytes())==s['sha256'], 'Odor index')
        else:
            require(sid in {d['id'] for d in use_guide.SOURCES.values()},'Unexamined source')
        if sid!=405:
            opinions.snapshot(s)
        s.update(status='reviewed', document_version=s['document_version'] or 'SHA-256 '+s['sha256'][:12])
        yield s
    for sid,key,authority,region,lang,title,version in [
        (501,'eu','EUR-Lex','EU','en','食品添加物規格 · 僅作編碼比對','EU 231/2012 · 原始版本'),
        (502,'codes.pdf','香港食物安全中心','HK','zh-Hant','食品添加劑編號系統 · 按編號排列','INS'),
        (503,'history','全國法規資料庫','TW','zh-TW','法規沿革',EDITION),
        (504,'copy','全國法規資料庫','TW','zh-TW','修正說明',EDITION)]:
        opinions.snapshot(links[key])
        yield dict(links[key],id=sid,authority=authority,jurisdiction=region,language=lang,title=title,
                   document_version=version,license_note=COPY if region=='TW' else FACTS,
                   document_kind='官方對照資料',status='reviewed')
    for key,p in profile['papers'].items():
        yield dict(id=10000+int(key),authority='EFSA',jurisdiction='EU',language='en',title=p['title'],
                   document_version=p['doi'],url=p['article'],published_date=p['issued'],license_note=FACTS,
                   retrieved_at=p['retrieved_at'],sha256=p['sha256'],document_kind='EFSA Journal · Europe PMC XML',
                   status='reviewed')


def import_facts(db,old,rows,audit,staged,reviewed_at):
    names = {a['id']:a for a in old.execute('SELECT * FROM additive')}
    for row in old.execute('SELECT * FROM category ORDER BY id'):
        insert(db,'category',dict(row))
    rules=use_guide.read_rules()
    cards=defaultdict(list)
    by_key={m['locator']:m for m in staged}
    def ref(aid,field,sid,loc):
        insert(db,'content_reference',dict(additive_id=aid,field_key=field,source_id=sid,locator=loc))
    for entry,item in zip(rows,audit,strict=True):
        pos, raw, key, aid = entry['position'],entry['raw'],item['annex'],item['id']
        m = by_key[key]
        name=names[aid]
        require(entry['record']==item['record']==m['record'] and name['stable_id']==item['stable_id']
                and norm(raw['中文品名'])==name['normalized_name'], 'Mapping '+key)
        cid=db.execute('SELECT id FROM category WHERE name_zh=?',(raw['類別'],)).fetchone()[0]
        source_id=law.FILES['A'+key.split('-')[0]]['source_id']
        loc=f"附表一 {key} · PDF 第 {preview.page_range(m['pages'])} 頁"
        effect,kind,example,source=use_guide.nutrient(raw,key) if key.startswith('08-') else rules.pop(key)
        code, section=source.split(':',1)
        sid=1 if code=='TW' else use_guide.SOURCES[code]['id']
        if key=='01-015':
            example='葡萄、柚、檸檬及柑桔的外包紙'
            sid,section=source_id,loc
        note=dict(category=cid,label=raw['類別'].split(' ',1)[1],position=pos,kind=kind,source=sid)
        odor=use_guide.ODORS.get(key)
        if odor:
            record=json.loads(opinions.snapshot(odor))['Record']
            require(record['RecordNumber']==odor['cid'] and record['RecordTitle']==odor['title']
                    and 'Odor' in str(record['Section']), 'Odor '+key)
            note['cid']=odor['cid']
            effect='調香時可帶出'+odor['aroma']+'，濃淡隨配方而變'
        if aid not in cards:
            insert(db,'additive',dict(name,review_status='reviewed',reviewed_at=reviewed_at,
                                      function_explanation_zh=effect))
        note.update(effect=effect,example=example)
        cards[aid].append(note)
        if odor:
            ref(aid,'aroma',405,f"PubChem CID {odor['cid']} · {odor['title']} · Odor")
        db.execute('INSERT INTO additive_category VALUES(?,?,1)',(aid,cid))
        use_loc=f"{note['label']} · CSV 第 {pos} 筆 · {section}"
        ref(aid,'function',sid,use_loc)
        insert(db,'food_use',dict(id=pos,additive_id=aid,food_example_zh=example,explanation_zh=effect,
                                  source_id=sid,locator=use_loc))
        insert(db,'additive_identifier',dict(additive_id=aid,scheme='TW',value=key,normalized_value=norm(key),
                                              source_id=source_id))
        for field,detail in [('annex_name',annex_review.NAMES.get(key)),('wording',annex_review.WORDS.get(key))]:
            if detail:
                ref(aid,field,source_id,loc+' · '+detail)
        scope=m['scope'].replace('\uf06d','μ')
        require(scope.strip(), 'Missing scope '+key)
        # These are versioned source excerpts. The amendment's split dates are evaluated per provision.
        insert(db,'regulatory_rule',dict(id=pos,additive_id=aid,jurisdiction='TW',status='unknown',
               food_category_text=raw['類別'],limit_type='other',raw_text=scope,
               restrictions='\n'.join(filter(None,[m['restriction'],m['notes']])).replace('\uf06d','μ') or None,
               source_id=source_id,source_record_key=key,locator=loc,reviewed_at=reviewed_at))
    require(not rules and len(cards)==len(names)==730,'Incomplete use map')
    for row in old.execute('SELECT * FROM content_reference ORDER BY id'):
        if row['field_key'] in ('csv_name','annex_name','tw_notice','spec_section','spec_pdf',
                                'comparison','enactment','summary','flavor_note'):
            ref(row['additive_id'],row['field_key'],row['source_id'],row['locator'])
    for aid,notes in cards.items():
        db.execute('INSERT INTO catalog_meta VALUES (?,?)',('card:'+names[aid]['stable_id'],
                   json.dumps(sorted(notes,key=lambda v:v['category']),ensure_ascii=False,separators=(',',':'))))
    return Counter(n['kind'] for notes in cards.values() for n in notes)


def check_edition(db):
    require(validate(db)==730,'Name coverage')
    require(db.execute("""SELECT count(*) FROM food_use u JOIN regulatory_rule r
            ON u.id=r.id AND u.additive_id=r.additive_id JOIN additive_identifier i
            ON i.additive_id=r.additive_id AND i.scheme='TW' AND i.value=r.source_record_key
            WHERE r.jurisdiction='TW' AND r.status='unknown' AND length(trim(r.raw_text))>0""").fetchone()[0]==804,
            'Missing statutory text or unexpected blanket status')
    require(not db.execute("""SELECT 1 FROM source WHERE status!='reviewed' OR length(sha256)!=64
            OR license_note IS NULL OR url NOT LIKE 'https://%'""").fetchone(),'Source provenance')
    pairs=db.execute("SELECT id,value FROM additive JOIN catalog_meta ON key='card:'||stable_id").fetchall()
    require(len(pairs)==730, 'Missing card')
    seen=set()
    for aid,notes in pairs:
        for n in json.loads(notes):
            pos=n['position']
            require(pos not in seen and db.execute("""SELECT 1 FROM food_use WHERE id=? AND additive_id=?
                AND explanation_zh=? AND food_example_zh=? AND source_id=?""",
                (pos,aid,n['effect'],n['example'],n['source'])).fetchone(),'Stale card')
            seen.add(pos)
    require(len(seen)==804,'Use coverage')
    require(db.execute('''SELECT count(DISTINCT c.additive_id) FROM evidence_claim c
            JOIN food_use u ON c.additive_id=u.additive_id
            JOIN content_reference r ON r.additive_id=c.additive_id AND r.field_key='function'
            WHERE u.explanation_zh IS NOT NULL''').fetchone()[0]>=50,'Evidence coverage')


def build():
    review=load('edition-review')
    for name,digest in review['files'].items():
        require(sha((ROOT/name).read_bytes())==digest,'Recheck changed input '+name)
    profile=load('edition-sources')
    annex_review.verify_site({k:opinions.snapshot(profile['links'][k]).decode('utf8') for k in ('law','history','copy')})
    opinions.verify_codes(profile)
    docs=list(documents(profile))
    rows=list(parse(opinions.snapshot(profile['links']['od']),'csv'))
    audit=json.loads((QA/'preview-reconciliation.json').read_text())
    staged=json.loads((ROOT/'data/normalized/law-stage.json').read_text())
    stamp=review['reviewed_at']
    with tempfile.TemporaryDirectory(dir=OUT.parent) as tmp, closing(sqlite3.connect(
            (preview.DEST/'catalog.db').as_uri()+'?mode=ro',uri=True)) as old:
        old.row_factory=sqlite3.Row
        legacy=dict(old.execute("SELECT key,value FROM catalog_meta WHERE key IN ('tw_changes','tw_timeline')"))
        book=json.loads(legacy['tw_changes'])
        changes={r['key']:r for r in book['entries']}
        require(len(changes)==50,'Law update')
        annex_review.export(rows,staged,changes)
        path=Path(tmp)/'catalog.db'
        with closing(sqlite3.connect(path)) as db, db:
            schema(db)
            for source in docs:
                insert(db,'source',source)
            uses=import_facts(db,old,rows,audit,staged,stamp)
            counts=opinions.add(db,profile,rows,audit,stamp)
            rebuild(db)
            db.executemany('INSERT INTO catalog_meta VALUES (?,?)', legacy.items())
            check_edition(db)
            fingerprint=sha('\n'.join(db.iterdump()).encode())
            meta=dict(schema_version='1',content_version='tw-'+fingerprint[:12],generated_at=str(stamp),
                      search_index_version='1',source_cutoff='2026-12-30',coverage='730',input_rows='804',
                      matched_rows='784',spec_rows='407',reviewed_uses_and_evidence=str(counts['evidence']),
                      edition='document-1',amendment_sha256=sha(legacy['tw_changes'].encode()),reviewer=review['reviewer'])
            db.executemany('INSERT INTO catalog_meta VALUES (?,?)',meta.items())
        require(not list(path.parent.glob('catalog.db-*')), 'Sidecars')
        meta.update(sha256=sha(path.read_bytes()),blockers=BLOCKERS,sources=docs)
        coverage=dict(names=730,annex_rows=804,amended_entries=len(changes),unresolved_original_dates=804,
                      category_count=18,food_use=uses,opinions=len(profile['papers']),assessments=counts,
                      unassessed_names=730-counts['evidence'],sources=len(docs))
        path.replace(OUT/'catalog.db')
        dump(OUT/'manifest.json',meta)
        dump(QA/'edition-coverage.json',coverage)
        dump(QA/'edition-validation.json',dict(status='BLOCKED',integrity_check='ok',foreign_key_errors=0,
             fts_rows=730,sidecars=[],**meta))
        print(meta['content_version'],meta['sha256'],coverage)


def gate():
    meta=json.loads((OUT/'manifest.json').read_text())
    require(sha((OUT/'catalog.db').read_bytes())==meta['sha256'],'Catalog digest')
    with closing(sqlite3.connect(':memory:')) as db, closing(sqlite3.connect(
            (OUT/'catalog.db').as_uri()+'?mode=ro',uri=True)) as src:
        src.backup(db)
        check_edition(db)
        require(dict(db.execute("SELECT key,value FROM catalog_meta"))['content_version']==meta['content_version'],'Edition')
    require(meta['blockers']==BLOCKERS,'Unexpected gate change')
    print('Catalog validation PASS',meta['content_version'],meta['sha256'])
    print('BLOCKED',*BLOCKERS)
    return 2


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--gate',action='store_true')
    if parser.parse_args().gate:
        raise SystemExit(gate())
    build()
