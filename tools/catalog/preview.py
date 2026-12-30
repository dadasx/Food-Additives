"""Build the isolated, non-publishable debug name index from the supplied files."""
import csv
import io
import json
import law
import amendment
import use_guide
import sqlite3
import tempfile
import uuid
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

from annex import PROFILE, checked_names, compact, reconcile, WORK
from catalog import CUR, QA, ROOT, dump, insert, load, norm, rebuild, require, schema, sha, validate

DEST = CUR/'preview3'
BASE = 'https://consumer.fda.gov.tw/Files/FoodAdditives/'
CATEGORIES = '一 二 三 四 五 六 七 八 九 十 十一 十一之一 十二 十三 十四 十五 十六 十七'.split()
BLOCKERS = ['PENDING_REVIEW', 'TW_LAW_REVIEW', 'SUPPLEMENT_LICENSE_REVIEW',
            'COMMON_50_NOT_VERIFIED', 'DEBUG_PREVIEW_ONLY']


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
    common = dict(jurisdiction='TW', language='zh-TW', status='needs_review',
                  license_note='授權與正式版本待查。連結為查證入口。')
    dataset = load('tw-od-9640')
    csv = dict(common, license_note=dataset['license']['name']+' · '+dataset['license']['url'])
    require(dataset['verification']['sha256']==PROFILE['csv']['sha256'], 'TW dataset changed')
    yield dict(**csv, id=1, authority=dataset['authority'], title=dataset['title']+' · '+PROFILE['csv']['file'],
               url=registry['TW-OD'], document_version=None, published_date=None,
               retrieved_at=dataset['verification']['downloaded_at'], sha256=PROFILE['csv']['sha256'], document_kind='CSV')
    for key, spec in law.FILES.items():
        code = '11 之 1' if key[1:]=='11a' else str(int(key[1:]))
        table = '一' if key[0]=='A' else '二'
        title = f"附表{table} · 第 {code} 類 {spec['category'].split(' ',1)[1]}"
        yield dict(**common, id=spec['source_id'], authority='使用者提供的附件', title=title,
                   url=registry['TW-LAW'], document_version=None, published_date=None,
                   retrieved_at=law.ARCHIVE['received_at'], sha256=spec['sha256'],
                   document_kind=Path(spec['filename']).suffix[1:])
    yield from amendment.sources()
    yield from use_guide.SOURCES.values()
    n = law.NOTICE
    yield dict(**common, id=300, authority='使用者轉錄全國法規資料庫', title=n['title']+' · 第 1 至 4 條',
               url=n['url'], document_version=n['revision']+' 修正', published_date=None,
               retrieved_at=n['recorded_at'], sha256=sha((CUR/'tw-notice.json').read_bytes()),
               document_kind='轉錄與分期施行摘要（待核實）')


def page_range(pages):
    return '–'.join(map(str, dict.fromkeys([pages[0],pages[-1]]))) if pages else ''


def law_references(m, reference):
    code, number = m['locator'].split('-')
    category = '11 之 1' if code=='11a' else str(int(code))
    place = f"附表一第 {category} 類 · 編號 {number} · PDF 第 {page_range(m['pages'])} 頁"
    if m['printed_pages']:
        place += f"（印刷第 {page_range(m['printed_pages'])} 頁）"
    if not m['equal']['name']:
        place += ' · 品名有異，僅為候選'
    if not (m['equal']['scope'] and m['equal']['restriction']):
        place += ' · 使用範圍、限量或限制與 CSV 有文字差異'
    if not m['equal']['notes']:
        place += ' · 類別備註與 CSV 有文字差異'
    reference('annex_name' if m['equal']['name'] else 'annex_candidate',
              law.FILES['A'+code]['source_id'], place)
    if m['spec_match']:
        spec = m['spec']
        page = 'PDF 第 '+page_range(spec['pages'])+' 頁' if spec['pages'] else 'ODT'
        reference('spec_section', law.FILES['B'+code]['source_id'],
                  f"附表二第 {category} 類 · § {spec['section']} · {page}")
    for note in m['notices']:
        reference('tw_notice', 300, note)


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
        refs = [by_record[r['record']] for r in entries if by_record[r['record']]['locator'] in names]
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
            m = by_record[entry['record']]
            law_references(m, reference)
            audit.append(dict(position=entry['position'], record=entry['record'], **group, status='needs_review',
                              annex=m['locator'], name_match=m['equal']['name'],
                              spec_section=m['spec_match'], spec_pdf=bool(link)))
    require(len(audit) == len(rows) == len(set(r['record'] for r in audit)), 'Row accounting')
    return sorted(audit,key=lambda r:r['position'])


def build():
    rows, matches = law.audit()
    _, legacy = reconcile(rows)
    require(all(all(m['equal_after_formatting'].values()) for m in legacy), 'PDF conflict')
    by_ref = {m['locator']: m for m in matches}
    for m in legacy:
        current = by_ref[m['locator']]
        require(current['record']==m['record'] and current['printed_pages']==m['pages']
                and all(current['equal'].values()), 'Legacy reconciliation drift')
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
                changes = amendment.attach(db, audit)
                uses = use_guide.attach(db, rows, audit)
                rebuild(db)
                count = validate(db, name_preview=True)
                links = db.execute("SELECT count(*) FROM content_reference WHERE field_key='spec_pdf'").fetchone()[0]
                refs = db.execute('SELECT * FROM content_reference ORDER BY rowid').fetchall()
                timeline = '\n\n'.join(f"{r['revision']} 修正 → {r['effective']} 施行\n{r['scope']}" for r in law.timeline())
                fingerprint = sha(json.dumps([docs, audit, checked_names(), refs, timeline, changes, uses],sort_keys=True).encode())
                meta = dict(schema_version='1',content_version='tw-index-'+fingerprint[:8],
                            generated_at=str(use_guide.PROFILE['indexed_at']),use_guide_sha256=uses,source_cutoff='unknown',
                            search_index_version='1',coverage=str(count),reviewed_uses_and_evidence='0',
                            preview='upload_names',input_rows=str(len(rows)),matched_rows=str(sum(m['equal']['name'] for m in matches)),
                            spec_rows=str(sum(m['spec_match'] for m in matches)), tw_timeline=timeline)
                meta['amendment_sha256']=sha(changes.encode())
                db.execute("INSERT INTO catalog_meta VALUES ('tw_changes',?)",(changes,))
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
        writer.writerow(['CSV資料列','分類','中文品名','英文品名','附表一定位','PDF 頁碼','品名比對','附表二節號','法規狀態','規格PDF候選網址（未驗證）'])
        cross = {r['record']:r for r in matches}
        for e in rows:
            r, m = e['raw'], cross.get(e['record'], {})
            writer.writerow([e['position'],r['類別'],r['中文品名'],r['英文品名'],m.get('locator',''),
                             page_range(m['pages']), '相符' if m['equal']['name'] else '候選',
                             m.get('spec',{}).get('section',''),'待核實',pdf_link(r) or ''])
        (WORK/'name-index.csv').write_bytes(out.getvalue().encode('utf-8-sig'))
        path.replace(DEST/'catalog.db')
        dump(DEST/'manifest.json',meta)
        print(meta['content_version'], count, len(audit), links, meta['sha256'])


if __name__ == '__main__':
    build()
