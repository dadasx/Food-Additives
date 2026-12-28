"""Reconcile the pinned L0040084 annexes. Never publish a rule from a comparison."""
import argparse
from collections import Counter
from pathlib import Path
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from annex import PROFILE, WORK, add_page, compact
from catalog import RAW, QA, dump, load, parse, require, sha

ARCHIVE = load('law-files')
FILES = ARCHIVE['files']
NOTICE = load('tw-notice')


def snapshot(path, expected):
    raw = path.read_bytes()
    require(sha(raw) == expected, f'Unexpected revision: {path.name}')
    RAW.mkdir(parents=True, exist_ok=True)
    dest = RAW/expected
    if not dest.exists():
        with dest.open('xb') as f:
            f.write(raw)
        dest.chmod(0o444)
    require(sha(dest.read_bytes()) == expected, 'Corrupt snapshot')


def unpack(path):
    import py7zr
    snapshot(path, ARCHIVE['sha256'])
    with tempfile.TemporaryDirectory() as tmp, py7zr.SevenZipFile(RAW/ARCHIVE['sha256']) as archive:
        folder = Path(ARCHIVE['filename']).stem
        expected = {folder+'/'+f['filename']: f for f in FILES.values()}
        members = archive.list()
        require(all(not m.is_symlink and (m.filename == folder if m.is_directory
                    else m.filename in expected and m.uncompressed == expected[m.filename]['bytes'])
                    for m in members), 'Unexpected archive member')
        require(Counter(m.filename for m in members if not m.is_directory) ==
                Counter(expected.keys()), 'Incomplete or duplicate member')
        archive.extractall(path=tmp)
        for name, spec in expected.items():
            snapshot(Path(tmp)/name, spec['sha256'])


def annex_one(key, spec):
    import pdfplumber
    rows, texts = [], []
    with pdfplumber.open(RAW/spec['sha256']) as pdf:
        require(len(pdf.pages) == spec['pages'], 'Annex I page count')
        for i, page in enumerate(pdf.pages, 1):
            # Include subscripts (e.g. B12) on their printed line, not on a separate baseline.
            text = page.extract_text(y_tolerance=7)
            tables = page.extract_tables({'text_y_tolerance': 7})
            page.close()
            footer = spec['printed_pages'][i-1]
            if footer:
                text, actual = text.rsplit('\n', 1)
                require(actual == str(footer), f'Unexpected footer {key}/{i}')
            texts.append(text)
            if not tables and (key, i) in [('A10', 8), ('A14', 2), ('A16', 4)]:
                continue
            require(len(tables) == 1, f'Unexpected tables {key}/{i}')
            table = tables[0]
            if i == 1:
                category = spec['category'].split(' ', 1)[1]
                require(compact(text.splitlines()[0]).endswith(compact(category)), 'Category changed')
                if table[0][1] is None:
                    table.pop(0)
                require(''.join(map(compact, table.pop(0))) == '編號品名使用食品範圍及限量使用限制',
                        f'Header changed {key}')
            if (key, i) == ('A07', 10):
                require(table.pop(0) == ['']*4, 'Unexpected page spacer')
            add_page(rows, table, i)
    require(len(rows) == spec['entries'], f'Row count {key}')
    notes = re.split(r'備\s*註\s*[:：]?', '\n'.join(texts))
    require(len(notes) == 2 and notes[1].strip(), f'Notes changed {key}')
    first = next(i for i,t in enumerate(texts,1) if '備註' in compact(t))
    return rows, notes[1].strip(), list(range(first, len(texts)+1))


def spec_pages(spec):
    path = RAW/spec['sha256']
    if spec['filename'].endswith('.ODT'):
        with ZipFile(path) as z:
            root = ET.fromstring(z.read('content.xml'))
            return ['\n'.join(''.join(e.itertext()) for e in root.iter() if e.tag.endswith('}p'))]
    data = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', str(path), '-'],
                          check=True, capture_output=True).stdout.decode()
    pages = data.removesuffix('\f').split('\f')
    require(len(pages) == spec['pages'], 'Annex II page count')
    return pages


HEADER = re.compile(r'§\s*(\d{5}|11-1-\d{3})')


def sections(code, pages, odt=False):
    # Headings can be stacked, duplicated, or at the bottom of the preceding page.
    lines = [(i, s.strip()) for i,p in enumerate(pages, 1) for s in p.splitlines()
             if s.strip() and not s.strip().isdigit()]
    prefix = '11-1-' if code == '11a' else code
    for index, (page, text) in enumerate(lines):
        header = HEADER.fullmatch(text)
        if not header:
            continue
        section = header[1]
        j = index+1
        while j < len(lines) and HEADER.fullmatch(lines[j][1]):
            j += 1
        require(j < len(lines), 'Section without heading')
        end, heading = lines[j]
        yield dict(section=section, heading=heading, in_category=section[:-3] == prefix,
                   pages=[] if odt else list(range(page, end+1)))


def same_name(pdf, row):
    zh, en = compact(row['中文品名']), compact(row['英文品名'])
    if en.startswith('(') and en.endswith(')'):
        en = en[1:-1]
    return compact(pdf) in (zh+en, zh+'('+en+')')


def compare(csv_rows):
    staged, b_index = [], {}
    candidates = load('law-candidates')
    for key, spec in FILES.items():
        code = key[1:]
        if key.startswith('B'):
            pages = spec_pages(spec)
            b_index[code] = list(sections(code, pages, spec['pages'] is None))
            continue
        rows, notes, note_pages = annex_one(key, spec)
        entries = {r['position']: r for r in csv_rows if r['raw']['類別'] == spec['category']}
        require(len(entries) == len(rows), f'Category total {key}')
        for row in rows:
            ref = code+'-'+row['number']
            name, scope, restriction = row['cells']
            exact = [i for i,r in entries.items() if same_name(name, r['raw'])]
            if ref in candidates:
                require(not exact, f'Unexpected exact name {ref}')
                entry = entries.pop(candidates.pop(ref))
            else:
                require(len(exact) == 1, f'Unresolved name {ref}')
                entry = entries.pop(exact[0])
            raw = entry['raw']
            equal = dict(name=bool(exact), scope=compact(scope)==compact(raw['使用食品範圍及限量']),
                         restriction=compact(restriction)==compact(raw['使用限制']),
                         notes=compact(notes)==compact(re.sub(r'</?br\s*/?>', '', raw['類別說明'], flags=re.I)))
            staged.append(dict(locator=ref, record=entry['record'], csv_position=entry['position'],
                pages=row['pages'], printed_pages=[spec['printed_pages'][p-1] for p in row['pages'] if spec['printed_pages'][p-1]],
                notes_pages=note_pages, name=name, scope=scope, restriction=restriction, notes=notes,
                equal=equal, law_status='unknown', effective_from=None, status='needs_review'))
        require(not entries, 'Unaccounted CSV row')
    require(not candidates and len(staged)==len(csv_rows)==len(set(r['record'] for r in staged)),
            'Incomplete reconciliation')
    for m in staged:
        code, number = m['locator'].split('-')
        raw = csv_rows[m['csv_position']-1]['raw']
        hits = [h for h in b_index[code] if h['in_category'] and h['section'][-3:] == number]
        m['spec_candidates'] = hits
        # Equal section numbers alone, partial names, multiple forms and cross-references are insufficient.
        m['spec_match'] = (m['equal']['name'] and len(hits)==1 and
                           compact(hits[0]['heading'])==compact(raw['中文品名']))
    return staged, b_index


def timeline():
    """Transcribe each amendment separately. Dates refer to amendments, never an entire snapshot."""
    both = '附表一、二修正部分'
    rows = [
        ('2018-06-19', '2019-07-01', both),
        ('2019-11-07', '2020-07-01', both),
        ('2020-08-11', '2022-07-01', both),
        ('2020-09-29', '2023-01-01', both),
        ('2021-02-22', '2022-07-01', both),
        ('2021-03-17', '2022-07-01', both),
        ('2021-06-23', '2024-01-01', '附表一修正部分'),
        ('2022-03-10', '2022-03-10', '該次修正中下列例外以外的部分'),
        ('2022-03-10', '2023-01-01', '附表一第 7 類 099 氮氣及附表二 § 07099 氮氣、§ 08112 乳鐵蛋白、§ 16006 單及雙脂肪酸甘油二乙醯酒石酸酯'),
        ('2023-08-10', '2024-01-01', both),
    ]
    revision = NOTICE['revision']
    rows.append((revision, revision, '附表一第 10 類香料修正部分'))
    for ref, ex in NOTICE['exceptions'].items():
        rows.append((revision, revision, f"附表一 {ref} {ex['name']}第 {ex['item']} 款 · 僅限{ex['scope']}"))
    rows.append((revision, NOTICE['deferred'], '附表一第 7、8、11、13 類其餘修正部分'))
    return [dict(revision=r, effective=d, scope=s) for r,d,s in rows]


def notice_links(m, name):
    ref = m['locator']
    code, number = ref.split('-')
    revision = NOTICE['revision']
    dates = []
    if ref in NOTICE['exceptions']:
        ex = NOTICE['exceptions'][ref]
        term = f"{ex['item']}.本品可用於{ex['scope']}"
        require(m['equal']['name'] and name == ex['name'] and compact(term) in compact(m['scope'])
                and ex['scope'] in NOTICE['articles']['4'] and ex['scope'] in NOTICE['note'],
                f'Incorrect exception {ref}')
        dates.append(f"附表一 {ref} 第 {ex['item']} 款 · 僅限{ex['scope']}的修正於 {revision} 施行。")
    if code == NOTICE['immediate_category']:
        dates.append(f'第 10 類香料本次修正於 {revision} 施行。')
    elif ref in ('07-071','08-260'):
        dates.append(f"第 {int(code)} 類在 {revision} 修正、未列為例外的部分自 {NOTICE['deferred']} 施行。"
                     "請依食品用途分別查閱。")
    if ref in ('07-099','08-112','16-006'):
        require(m['spec_match'], 'Historical exception heading')
        section = m['spec_candidates'][0]['section']
        require(section+name in compact(NOTICE['articles']['4']), 'Historical section')
        annex = '附表一第 7 類 099 及' if ref == '07-099' else ''
        dates.append(f'2022-03-10 修正的{annex}附表二 § {section} 於 2023-01-01 施行。')
    return dates


def audit():
    for spec in [PROFILE['csv'], *FILES.values()]:
        require(sha((RAW/spec['sha256']).read_bytes())==spec['sha256'], 'Source digest mismatch')
    rows = list(parse((RAW/PROFILE['csv']['sha256']).read_bytes(), 'csv'))
    staged, b_index = compare(rows)
    for m in staged:
        m['notices'] = notice_links(m, rows[m['csv_position']-1]['raw']['中文品名'].strip())
    public = [{k:v for k,v in m.items() if k not in ['name','scope','restriction','notes','spec_candidates']}
              for m in staged]
    for record, m in zip(public,staged):
        if m['spec_match']:
            h, = m['spec_candidates']
            record['spec'] = dict(section=h['section'],pages=h['pages'])
    dump(WORK/'law-stage.json',staged)
    dump(WORK/'law-sections.json',b_index)
    summary = dict(status='BLOCKED', rows=len(staged), reviewed_rules=0, csv_sha256=PROFILE['csv']['sha256'],
                   archive_sha256=ARCHIVE['sha256'], pdf_pages=sum(f['pages'] or 0 for f in FILES.values()),
                   equal_all=sum(all(m['equal'].values()) for m in staged),
                   differences=Counter(k for m in staged for k,v in m['equal'].items() if not v),
                   scope_or_restriction_differences=sum(not(m['equal']['scope'] and m['equal']['restriction']) for m in staged),
                   continued=sum(len(m['pages'])>1 for m in staged), section_headers=sum(map(len,b_index.values())),
                   same_number=sum(bool(m['spec_candidates']) for m in staged),
                   matched_sections=sum(m['spec_match'] for m in staged), notice_origin=NOTICE['origin'])
    dump(QA/'law-audit.json',dict(**summary,timeline=timeline(),records=public))
    print(summary)
    return rows, public


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--archive',type=Path)
    p.add_argument('--csv',type=Path)
    args = p.parse_args()
    if args.archive:
        unpack(args.archive)
    if args.csv:
        snapshot(args.csv, PROFILE['csv']['sha256'])
    audit()
