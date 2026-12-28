"""Build the isolated, non-publishable debug name index from the supplied files."""
import csv
import io
import json
import re
import sqlite3
import tempfile
import uuid
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

from annex import PROFILE, FILES, checked_names, compact, reconcile, WORK
from catalog import CUR, QA, RAW, ROOT, dump, insert, load, norm, parse, rebuild, require, schema, sha, validate

DEST = ROOT/'app/src/debug/assets/catalog'
BASE = 'https://consumer.fda.gov.tw/Files/FoodAdditives/'
CATEGORIES = '一 二 三 四 五 六 七 八 九 十 十一 十一之一 十二 十三 十四 十五 十六 十七'.split()
BLOCKERS = ['USER_UPLOAD_ONLY', 'PENDING_REVIEW', 'TW_LAW_REVIEW', 'LICENSE_UNVERIFIED',
            'COMMON_50_NOT_VERIFIED', 'DEBUG_NAME_INDEX_ONLY']


def pdf_link(row):
    """Only one unambiguous PDF inside the same TFDA folder with a matching Chinese name."""
    field = row['規格']
    if not field.startswith(BASE):
        return None
    parts = field[len(BASE):].replace('\\', '/').split('@@@')
    folder = parts[0].partition('/')[0]
    pdfs = {p for p in parts if p.lower().endswith('.pdf')}
    if len(pdfs) != 1 or not folder.isascii() or not folder.isdigit():
        return None
    path = pdfs.pop()
    sub, _, name = path.partition('/')
    if (folder != sub or '..' in path or any(x in name for x in '/%#:?@')
            or any(ord(c)<32 for c in name) or not compact(row['中文品名'])
            or compact(row['中文品名']) not in compact(name)):
        return None
    return BASE + quote(path)


def name_key(row):
    # This groups display labels, never legal records or substance identities.
    en = compact(row['英文品名'])
    if en.startswith('(') and en.endswith(')'):
        en = en[1:-1]
    return sha((norm(row['中文品名'])+'\n'+en).encode())


def sources():
    registry = load('registry')
    for code, spec in [('0', PROFILE['csv']), *FILES.items()]:
        od = code == '0'
        yield dict(id=1 if od else int(code), authority='使用者提供的附件', jurisdiction='TW',
                   title=spec['file'] if od else f"附表一 · 第 {code} 類 {spec['label']}",
                   url=registry['TW-OD' if od else 'TW-LAW'], document_version=None,
                   published_date=None, retrieved_at=spec.get('received_at', PROFILE['received_at']),
                   license_note='授權與正式版本待查。下列連結為查證入口，原檔以 SHA-256 識別。',
                   sha256=spec['sha256'], language='zh-TW', document_kind='CSV' if od else 'PDF',
                   status='needs_review')


def build_index(db, rows, matches, ids, docs):
    names = checked_names()
    by_record = {m['record']: m for m in matches}
    groups = defaultdict(list)
    for row in rows:
        groups[name_key(row['raw'])].append(row)
    next_id = max([int(n['local_id']) for n in names.values()]+[v['id'] for v in ids.values()])+1
    for s in docs:
        insert(db, 'source', s)
    audit = []
    for label_key, entries in groups.items():
        refs = [by_record[r['record']] for r in entries if r['record'] in by_record]
        require(len(refs) <= 1, 'Check annex identity')
        if refs:
            name = names[refs[0]['locator']]
            key = dict(stable_id=name['stable_id'], id=int(name['local_id']))
            require(ids.setdefault(label_key, key) == key, 'Changed preview identity')
        if label_key not in ids:
            ids[label_key] = dict(stable_id=str(uuid.uuid4()), id=next_id)
            next_id += 1
        group = ids[label_key]
        aid = group['id']
        uuid.UUID(group['stable_id'])
        first = entries[0]['raw']
        zh = first['中文品名'].strip()
        en = ' '.join(first['英文品名'].split())
        if refs:
            en = name['en']
            if refs[0]['locator'] in ('16-031','16-032','16-033'):
                en = en[1:-1]
        insert(db, 'additive', dict(**group, name_zh=zh, name_en=en, normalized_name=norm(zh),
               kind='unknown', review_status='needs_review', is_active=1, primary_source_id=1))
        for entry in entries:
            row = entry['raw']
            tag, category = row['類別'].split(' ', 1)
            cid = CATEGORIES.index(tag[1:-1])+1
            db.execute("INSERT OR IGNORE INTO category(id,scheme,code,name_zh,source_id) VALUES(?,'TW',?,?,1)",
                       (cid, f'{cid:02}', row['類別']))
            require(db.execute('SELECT name_zh FROM category WHERE id=?',(cid,)).fetchone()==(row['類別'],),
                    'Ambiguous category')
            db.execute('INSERT INTO additive_category VALUES(?,?,1)', (aid,cid))
            def reference(field, source, locator):
                db.execute('INSERT OR IGNORE INTO content_reference(additive_id,field_key,source_id,locator) '
                           'VALUES(?,?,?,?)', (aid,field,source,locator))
            reference('csv_name', 1, f"{row['類別']} · CSV 第 {entry['position']} 筆")
            link = pdf_link(row)
            if link:
                reference('spec_pdf', 1, link)
            m = by_record.get(entry['record'])
            if m:
                code, number = m['locator'].split('-')
                pages = '–'.join(map(str, m['pages']))
                reference('annex_name', int(code), f'附表一第 {code} 類 · 編號 {number} · 第 {pages} 頁')
            audit.append(dict(position=entry['position'], record=entry['record'], **group, status='needs_review',
                              annex=m['locator'] if m else None, spec_pdf=bool(link)))
    require(len(audit) == len(rows) == len(set(r['record'] for r in audit)), 'Row accounting')
    return sorted(audit,key=lambda r:r['position'])


def build():
    raw = (RAW/PROFILE['csv']['sha256']).read_bytes()
    require(sha(raw)==PROFILE['csv']['sha256'], 'Unexpected CSV')
    for f in FILES.values():
        require(sha((RAW/f['sha256']).read_bytes())==f['sha256'], 'Changed PDF')
    rows = list(parse(raw,'csv'))
    _, matches = reconcile(rows)
    require(all(all(m['equal_after_formatting'].values()) for m in matches), 'PDF conflict')
    docs = list(sources())
    ids = load('preview-ids') if (CUR/'preview-ids.json').exists() else {}
    DEST.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEST.parent) as tmp:
        path = Path(tmp)/'catalog.db'
        db = sqlite3.connect(path)
        try:
            schema(db)
            with db:
                audit = build_index(db, rows, matches, ids, docs)
                for field in ('id','stable_id'):
                    require(len(set(r[field] for r in ids.values())) == len(ids), 'Duplicate ID')
                rebuild(db)
                count = validate(db, name_preview=True)
                links = db.execute("SELECT count(*) FROM content_reference WHERE field_key='spec_pdf'").fetchone()[0]
                fingerprint = sha(json.dumps([docs, audit, checked_names(), 1],sort_keys=True).encode())
                meta = dict(schema_version='1',content_version='tw-index-'+fingerprint[:8],
                            generated_at=str(PROFILE['csv']['received_at']),source_cutoff='unknown',
                            search_index_version='1',coverage=str(count),reviewed_uses_and_evidence='0',
                            preview='upload_names',input_rows=str(len(rows)),matched_rows=str(len(matches)))
                db.executemany('INSERT INTO catalog_meta VALUES (?,?)',meta.items())
        finally:
            db.close()
        require(not list(path.parent.glob('catalog.db-*')), 'Sidecars')
        meta.update(sha256=sha(path.read_bytes()),blockers=BLOCKERS,sources=docs)
        dump(CUR/'preview-ids.json',ids)
        dump(QA/'preview-reconciliation.json',audit)
        dump(QA/'preview-validation.json',dict(status='BLOCKED', integrity_check='ok', foreign_key_errors=0,
             fts_rows=count, sidecars=[], spec_links=links, categories=Counter(e['raw']['類別'] for e in rows),
             name_zh_normalized=len({norm(e['raw']['中文品名']) for e in rows}), reviewed_law=0, **meta))
        out = io.StringIO(newline='')
        writer = csv.writer(out)
        writer.writerow(['CSV資料列','分類','中文品名','英文品名','附表一定位','印刷頁碼','法規狀態','規格PDF候選網址（未驗證）'])
        cross = {r['record']:r for r in matches}
        for e in rows:
            r, m = e['raw'], cross.get(e['record'], {})
            writer.writerow([e['position'],r['類別'],r['中文品名'],r['英文品名'],m.get('locator',''),
                             '–'.join(map(str,m.get('pages',[]))),'待核實',pdf_link(r) or ''])
        (WORK/'name-index.csv').write_bytes(out.getvalue().encode('utf-8-sig'))
        path.replace(DEST/'catalog.db')
        dump(DEST/'manifest.json',meta)
        print(meta['content_version'], count, len(audit), links, meta['sha256'])


if __name__ == '__main__':
    build()
