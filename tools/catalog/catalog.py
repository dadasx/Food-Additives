"""Build a reviewed SQLite catalog from immutable source records and Room schema v1."""
import argparse
import csv
import hashlib
import io
import json
import re
import sqlite3
import tempfile
from decimal import Decimal
import unicodedata
import uuid
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from pathlib import Path
from snapshot import ROOT, RAW, check

CUR = ROOT/'data/curated'
QA = ROOT/'data/reports'
OUT = ROOT/'app/src/main/assets/catalog'
FIELDS = set('類別 中文品名 英文品名 使用食品範圍及限量 使用限制 規格 類別說明'.split())
SCHEMA = next((ROOT/'app/schemas').glob('*/1.json'))
TABLES = json.loads(SCHEMA.read_text())['database']['entities']

def require(condition, reason):
    if not condition:
        raise ValueError(reason)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(name):
    return json.loads((CUR/(name+'.json')).read_text(encoding='utf8'))

def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True)+'\n', encoding='utf8')

def norm(text):
    return ' '.join(unicodedata.normalize('NFKC',text or '').lower().split())

def tokens(text):
    prev = None
    for c in text:
        if 'CJK UNIFIED IDEOGRAPH' in unicodedata.name(c,'') or 'CJK COMPATIBILITY IDEOGRAPH' in unicodedata.name(c,''):
            h = format(ord(c),'x')
            yield 'u'+h
            if prev:
                yield 'b'+prev+h
            prev = h
        else:
            prev = None
    yield from ('w'+s for s in re.findall('[a-z0-9]+',text))

def parse(raw, fmt):
    text = raw.decode('utf-8-sig')
    if fmt=='csv':
        reader=csv.DictReader(io.StringIO(text, newline=''), strict=True)
        require(set(reader.fieldnames or [])==FIELDS and len(reader.fieldnames)==len(FIELDS),'CSV schema')
        rows=list(reader)
    elif fmt=='json':
        rows=json.loads(text)
    else:
        raise ValueError('Expected CSV or JSON')
    require(isinstance(rows,list) and rows,'Missing records')
    counts=Counter()
    for n,row in enumerate(rows,1):
        require(isinstance(row,dict) and set(row)==FIELDS and all(isinstance(x,str) or (fmt=='json' and x is None) for x in row.values()),f'Schema at record {n}')
        digest=sha(json.dumps(row, sort_keys=True, ensure_ascii=False).encode())
        counts[digest]+=1
        yield dict(record=f'{digest}-{counts[digest]}', position=n, raw=row)

def schema(db):
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('PRAGMA journal_mode=DELETE')
    db.execute('PRAGMA user_version=1')
    for t in TABLES:
        for stmt in [t]+t.get('indices',[]):
            db.execute(stmt['createSql'].replace('${TABLE_NAME}',t['tableName']))

def insert(db,table,record):
    allowed={e['tableName']:{f['columnName'] for f in e['fields']} for e in TABLES}
    require(table in allowed and record.keys()<=allowed[table], 'Unknown table or field')
    cols=','.join('"{}"'.format(k) for k in record)
    db.execute(f"INSERT INTO {table} ({cols}) VALUES ({','.join('?'*len(record))})",list(record.values()))

def rebuild(db):
    db.execute('DELETE FROM additive_fts')
    db.execute('DELETE FROM search_document')
    def items(sql,key):
        return [norm(s) for (s,) in db.execute(sql,(key,)) if s]
    for key,zh,en,summary,function in db.execute('SELECT id,name_zh,name_en,summary_zh,function_explanation_zh FROM additive ORDER BY id'):
        names='\n'.join(filter(None,map(norm,[zh,en])))
        aliases='\n'.join(items('SELECT alias FROM additive_alias WHERE additive_id=? ORDER BY id',key))
        ids='\n'.join(items("SELECT scheme||value FROM additive_identifier WHERE additive_id=? ORDER BY id",key))
        body='\n'.join([norm(summary),norm(function)]+items('SELECT name_zh FROM category JOIN additive_category ON category.id=category_id WHERE additive_id=? ORDER BY category_id',key))
        examples=items("SELECT explanation_zh||' '||food_example_zh FROM food_use WHERE additive_id=? ORDER BY id",key)
        if examples:
            body+='\n'+'\n'.join(examples)
        terms=' '.join(sorted(set(tokens('\n'.join([names,aliases,ids,body])))))
        db.execute('INSERT INTO search_document VALUES (?,?,?,?,?,?)',(key,names,aliases,ids,body,terms))
        db.execute('INSERT INTO additive_fts(rowid,index_terms) VALUES (?,?)',(key,terms))

def legal_state(status,start,end,cutoff):
    require(status in ('permitted_with_conditions','prohibited','not_listed','unknown'),'Unknown legal status')
    if not start:
        require(status=='unknown','Missing effective date')
        return 'unknown'
    first=date.fromisoformat(start)
    last=date.fromisoformat(end) if end else None
    require(last is None or last>=first,'Inverted date range')
    if first>cutoff:
        return 'not_yet_effective'
    if last and last<cutoff:
        return 'historical'
    return status

def check_supplement(table,row):
    if table=='additive_identifier':
        require(row['scheme'] in ('INS','E','CAS','TW','JECFA','OTHER'),'Unknown identifier scheme')
        require(row['normalized_value']==norm(row['value']) and bool(row['normalized_value']),'Identifier normalization')
    if table=='additive_alias':
        require(row['normalized_alias']==norm(row['alias']) and bool(row['normalized_alias']),'Alias normalization')
    if table=='regulatory_rule':
        require(row['jurisdiction']!='TW','Use TW reconciliation for Taiwanese rules')
        require(row['status'] in ('permitted_with_conditions','prohibited','not_listed','unknown','not_yet_effective','historical'),'Legal status')
        require(row['status']=='unknown' or row.get('effective_from'),'Missing date')
    if table=='attention_tag':
        require(row['tag'] in ('contains_sodium','contains_phosphorus','sensitivity','other'),'Unknown attention tag')
    for field,value in row.items():
        if value is None:
            continue
        if field in ('effective_from','effective_to','published_date','assessment_date'):
            require(date.fromisoformat(value).isoformat()==value,'ISO date required')
        if field.endswith('_decimal'):
            require(isinstance(value,str) and re.fullmatch(r'[0-9]+(?:[.][0-9]+)?',value),'Expected exact nonnegative decimal string')
    if table=='adi_assessment':
        low,high=row.get('low_decimal'),row.get('high_decimal')
        require(row['status']=='numeric' or (low is None and high is None),'Non-numeric ADI has values')
        if low and high:
            require(Decimal(low)<=Decimal(high),'ADI interval')

def validate(db, *, name_preview=False):
    require(db.execute('PRAGMA integrity_check').fetchall()==[('ok',)],'integrity_check')
    require(not db.execute('PRAGMA foreign_key_check').fetchall(),'foreign_key_check')
    if name_preview:
        for table in ['regulatory_rule', 'food_use', 'attention_tag', 'evidence_claim', 'adi_assessment',
                      'additive_alias', 'additive_identifier', 'additive_relationship']:
            require(not db.execute(f'SELECT 1 FROM {table}').fetchone(), 'Preview limited to names')
        require(not db.execute("SELECT 1 FROM additive WHERE review_status!='needs_review' OR kind!='unknown' "
                               "OR summary_zh IS NOT NULL OR function_explanation_zh IS NOT NULL").fetchone(),
                'Unexpected claim in preview')
    else:
        for table in ['additive','attention_tag','evidence_claim']:
            require(not db.execute(f"SELECT 1 FROM {table} WHERE review_status!='reviewed'").fetchone(),'Unreviewed content')
    for table in ['content_reference','regulatory_rule','attention_tag','adi_assessment','evidence_reference','food_use']:
        require(not db.execute(f"SELECT 1 FROM {table} WHERE coalesce(trim(locator),'')=''").fetchone(), 'Missing locator')
    require(not db.execute("""SELECT 1 FROM evidence_claim e WHERE NOT EXISTS
        (SELECT 1 FROM evidence_reference r WHERE r.claim_id=e.id) OR evidence_grade NOT IN ('A','B','C','D','U')
        OR trim(reason_zh)='' OR trim(reviewer)='' OR trim(limitations)='' OR exposure IS NULL OR population IS NULL""").fetchone(),'Unsubstantiated claim')
    require(not db.execute("""SELECT 1 FROM adi_assessment WHERE status NOT IN
        ('numeric','unknown','not_specified','not_allocated','withdrawn','not_applicable')
        OR (status='numeric' AND (high_decimal IS NULL OR chemical_basis IS NULL OR unit IS NULL OR assessment_date IS NULL))""").fetchone(),'Incomplete ADI')
    n=db.execute('SELECT count(*) FROM additive').fetchone()[0]
    require(not db.execute("""SELECT 1 FROM regulatory_rule WHERE limit_type NOT IN
        ('numeric','gmp','quantum_satis','prohibited','not_stated','other')
        OR (limit_type='numeric' AND (max_value_decimal IS NULL OR unit IS NULL))""").fetchone(),'Incomplete legal limits')
    require(n==db.execute('SELECT count(*) FROM additive_fts').fetchone()[0]==db.execute(
        '''SELECT count(*) FROM search_document d JOIN additive_fts f ON f.rowid=d.additive_id
           WHERE d.index_terms=f.index_terms AND length(d.index_terms)>0''').fetchone()[0],'FTS mismatch')
    db.execute("INSERT INTO additive_fts(additive_fts) VALUES('integrity-check')")
    return n

def prepare(rows, ids, reviews):
    seen=set()
    queue=defaultdict(list)
    for entry in rows:
        rec=entry['record']
        row=entry['raw']
        review=reviews.get(rec,{})
        status=review.get('status','needs_review')
        require(status in ('reviewed','rejected','needs_review'),'Review status')
        entry['status']=status
        if status=='rejected':
            require(review.get('reason'),'Missing exclusion reason')
            entry['reason']=review['reason']
        if not norm(row['中文品名']):
            entry.update(status='needs_review',reason='Missing name')
        elif status=='reviewed':
            key=review['entity_key']
            if key not in ids:
                ids[key]={'stable_id':str(uuid.uuid4()),'id':1+max((x['id'] for x in ids.values()),default=0)}
            entry.update(ids[key])
            require(review['reviewer'] and review['locator'] and review['reviewed_at'],'Missing reviewer or locator')
        queue[norm(row['中文品名'])].append(rec)
        seen.add(rec)
    require(len(seen)==len(rows),'Reconciliation')
    return {k:v for k,v in queue.items() if len(v)>1}

def publish_rows(db,rows,reviews,od_id,law_id,cutoff):
    names={}
    states=Counter()
    for entry in rows:
        if entry['status']!='reviewed':
            continue
        raw=entry['raw']
        rev=reviews[entry['record']]
        key=entry['id']
        zh=rev.get('canonical_zh',raw['中文品名'])
        en=rev.get('canonical_en',raw['英文品名'])
        if key not in names:
            names[key]=(zh,en)
            db.execute('INSERT INTO additive VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',
                (key,entry['stable_id'],zh,en,norm(zh),rev['kind'],rev.get('summary'),rev.get('function'),
                 'reviewed',1,rev['reviewed_at'],od_id))
        require(names[key]==(zh,en),'Ambiguous identity')
        db.execute('INSERT INTO content_reference(additive_id,field_key,source_id,locator) VALUES(?,?,?,?)',
                   (key,'identity',od_id,'#'+str(entry['position'])+' '+entry['record']))
        db.execute("INSERT OR IGNORE INTO category(scheme,code,name_zh,source_id) VALUES('TW',?,?,?)",
                   (rev['category_code'],raw['類別'],od_id))
        cid,label=db.execute("SELECT id,name_zh FROM category WHERE scheme='TW' AND code=?",(rev['category_code'],)).fetchone()
        require(label==raw['類別'],'Category conflict')
        db.execute('INSERT OR IGNORE INTO additive_category VALUES(?,?,?)',(key,cid,od_id))
        require(rev['kind'] in ('additive','group','ingredient','processing_aid','unknown'),'Unknown kind')
        require(rev['rules'],'Record without a rule')
        for i,rule in enumerate(rev['rules']):
            start=rule.get('effective_from')
            end=rule.get('effective_to')
            state=legal_state(rule['status'],start,end,cutoff)
            require(rule['locator'] and raw['使用食品範圍及限量'],'Incomplete rule')
            states[state]+=1
            insert(db,'regulatory_rule',dict(additive_id=key,jurisdiction='TW',status=state,
                food_category_text=rule['food_category_text'],limit_type=rule.get('limit_type','other'),
                raw_text=raw['使用食品範圍及限量'],restrictions=raw['使用限制'],effective_from=start,effective_to=end,
                published_date=rule.get('published_date'),source_id=law_id,source_record_key=entry['record']+'#'+str(i),
                locator=rule['locator'],reviewed_at=rev['reviewed_at']))
    return states

def build(args):
    sources=load('sources')
    reviews=load('reviews')
    ids=load('id-map')
    extras=load('supplements')
    now=int(datetime.now(timezone.utc).timestamp()*1000)
    rows=[]
    if args.file:
        raw=args.file.read_bytes()
        rows=list(parse(raw,args.format))
        digest=sha(raw)
        snapshot=RAW/digest
        if not snapshot.exists():
            RAW.mkdir(parents=True,exist_ok=True)
            with snapshot.open('xb') as f:
                f.write(raw)
            snapshot.chmod(0o444)
        require(sha(snapshot.read_bytes())==digest,'Changed snapshot')
    elif not args.unavailable:
        raise ValueError('Provide an official snapshot or explicitly use --unavailable')
    duplicates=prepare(rows,ids,reviews)
    dump(ROOT/'data/normalized/rows.json',rows)
    dump(QA/'reconciliation.json',[{k:v for k,v in row.items() if k!='raw'} for row in rows])
    dump(QA/'ambiguity.json',duplicates)
    for field in ('stable_id','id'):
        require(len({item[field] for item in ids.values()})==len(ids),'ID collision')
    for item in ids.values():
        uuid.UUID(item['stable_id'])
        require(isinstance(item['id'],int) and item['id']>0,'Invalid local ID')
    dump(CUR/'id-map.json',ids)
    counts=Counter(r['status'] for r in rows)
    require(sum(counts.values())==len(rows),'Row reconciliation')
    if args.normalize_only:
        return
    if args.unavailable:
        require(not (sources or reviews or extras or rows),'Do not replace reviewed data with empty catalog')
    cutoff=date.fromisoformat(args.cutoff) if args.cutoff else None
    lookup={s['id']:s for s in sources}
    if counts['reviewed']:
        require(cutoff and lookup[args.od_id]['sha256']==digest and args.od_id!=args.law_id,'Check snapshot source and date')
        require(lookup[args.law_id]['jurisdiction']=='TW','Check legal source')
    QA.mkdir(parents=True,exist_ok=True)
    OUT.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT.parent) as tmp:
        path=Path(tmp)/'catalog.db'
        db=sqlite3.connect(path)
        try:
            schema(db)
            with db:
                for s in sources:
                    check(s['url'])
                    require(s['status']=='reviewed' and s['license_note'] and s['document_version']
                            and re.fullmatch('[a-f0-9]{64}',s['sha256'])
                            and sha((RAW/s['sha256']).read_bytes())==s['sha256'],'Unverified source')
                    insert(db,'source',s)
                states=publish_rows(db,rows,reviews,args.od_id,args.law_id,cutoff)
                for table,records in extras.items():
                    require(table in {'additive_alias','additive_identifier','attention_tag','content_reference',
                            'adi_assessment','evidence_claim','evidence_reference','food_use','additive_relationship',
                            'regulatory_rule','category','additive_category'},'Bad supplement')
                    for record in records:
                        check_supplement(table,record)
                        insert(db,table,record)
                facts=db.execute('''SELECT count(*) FROM additive a WHERE function_explanation_zh IS NOT NULL
                    AND EXISTS(SELECT 1 FROM evidence_claim WHERE additive_id=a.id)
                    AND EXISTS(SELECT 1 FROM content_reference WHERE additive_id=a.id AND field_key='function')''').fetchone()[0]
                rebuild(db)
                n=validate(db)
                blocked=[]
                if not rows: blocked.append('NO_OFFICIAL_SNAPSHOT')
                if rows and not sources: blocked.append('SOURCE_AND_LICENSE_REVIEW')
                if not n: blocked.append('NO_REVIEWED_ENTRIES')
                if counts['needs_review']: blocked.append('PENDING_REVIEW')
                if not states or states['unknown']: blocked.append('TW_LAW_REVIEW')
                if facts<50: blocked.append('COMMON_50_NOT_VERIFIED')
                version='unavailable-1' if args.unavailable else 'tw-'+sha(json.dumps(
                    [digest,ids,reviews,sources,extras,str(cutoff)],sort_keys=True).encode())[:16]
                meta=dict(schema_version='1',content_version=version,generated_at=str(now),
                          source_cutoff=str(cutoff) if cutoff else 'unknown',search_index_version='1',
                          coverage=str(n),reviewed_uses_and_evidence=str(facts))
                db.executemany('INSERT INTO catalog_meta VALUES(?,?)',meta.items())
            db.execute('PRAGMA wal_checkpoint(TRUNCATE)')
        finally:
            db.close()
        require(not list(path.parent.glob('catalog.db-*')),'Leftover sidecars')
        digest_db=sha(path.read_bytes())
        meta.update(sha256=digest_db,blockers=blocked,sources=sources)
        # Keep exploratory imports separate from the active document edition.
        active=OUT/'manifest.json'
        report_dir=QA
        if active.exists() and json.loads(active.read_text()).get('edition') and blocked:
            report_dir=QA/'staging'
            require(not args.unavailable,'An empty seed cannot replace the installed document edition')
        dump(report_dir/'sources.json',dict(registry=load('registry'),snapshots=sources,
            pending_file=dict(name=args.file.name, sha256=digest) if args.file and not counts['reviewed'] else None))
        dump(report_dir/'coverage.json',dict(original_rows=len(rows) if args.file else None,
             reviewed=counts['reviewed'],pending=counts['needs_review'],excluded=counts['rejected'],
             distinct_entries=n,merged_rows=counts['reviewed']-n,rule_status=states,conditions=sum(states.values()),
             common_uses_with_evidence=facts,common_target=50))
        dump(report_dir/'validation.json',dict(status='BLOCKED' if blocked else 'REVIEW_REQUIRED',
             asset_written=not blocked or args.unavailable,integrity_check='ok',foreign_key_errors=0,fts_rows=n,sidecars=[],**meta))
        if blocked and not args.unavailable:
            print('BLOCKED: retaining previous main asset', blocked)
            raise SystemExit(2)
        path.replace(OUT/'catalog.db')
        dump(OUT/'manifest.json',meta)
        print(version,n,digest_db,blocked)
    if args.gate and blocked:
        raise SystemExit(2)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--file',type=Path)
    p.add_argument('--format',choices=['csv','json'],default='csv')
    p.add_argument('--cutoff')
    p.add_argument('--od-id',type=int)
    p.add_argument('--law-id',type=int)
    p.add_argument('--normalize-only',action='store_true')
    p.add_argument('--unavailable',action='store_true')
    p.add_argument('--gate',action='store_true')
    build(p.parse_args())
