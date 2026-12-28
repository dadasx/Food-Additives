"""Compare uploaded TW PDFs to a pinned CSV. No inference of legal validity."""
import argparse
import csv
import re
from collections import Counter
from pathlib import Path

from catalog import CUR, QA, RAW, ROOT, dump, load, norm, parse, require, sha

WORK = ROOT / 'data/normalized'
PROFILE = load('annex-profile')
FILES = PROFILE['files']
HEAD = ['編號', '品名', '使用食品範圍及限量', '使用限制']
CODES = {'(十五)': '15', '(十六)': '16', '(十七)': '17'}


def compact(text):
    return ''.join(norm(text).split())


def record_files(paths):
    """Read only known snapshots. Never identify an annex by filename alone."""
    expected = {spec['sha256'] for spec in FILES.values()} | {PROFILE['csv']['sha256']}
    seen = {}
    RAW.mkdir(exist_ok=True, parents=True)
    for path in sorted(paths, key=lambda p: p.name):
        raw = path.read_bytes()
        digest = sha(raw)
        require(digest in expected, f'Unexpected input, check revision first: {path.name}')
        dest = RAW / digest
        if not dest.exists():
            with dest.open('xb') as out:
                out.write(raw)
            dest.chmod(0o444)
        require(sha(dest.read_bytes()) == digest, 'Snapshot corrupted')
        seen.setdefault(digest, []).append(path.name)
    for digest in expected:
        require(sha((RAW/digest).read_bytes()) == digest, 'Missing or corrupted input')
    if seen:
        dump(QA/'uploads.json', dict(files=seen, count=len(paths),
             unique=len(seen), duplicates=len(paths)-len(seen),
             origin='user_upload', original_url=None, license=None, effective_from=None,
             metadata=PROFILE))


def add_page(rows, table, page):
    for i, cells in enumerate(table):
        require(len(cells) == 4 and all(isinstance(x, str) for x in cells), 'Table structure changed')
        number, *values = cells
        if number:
            require(re.fullmatch(r'[0-9]{3}', number) and values[0] and values[1], 'Incomplete row')
            require(not rows or number > rows[-1]['number'], 'Duplicate or reordered number')
            rows.append(dict(number=number, cells=values, pages=[page]))
        else:
            require(i == 0 and rows and rows[-1]['pages'][-1] == page-1 and any(values),
                    'Orphaned continuation')
            rows[-1]['pages'].append(page)
            rows[-1]['cells'] = ['\n'.join(filter(None, pair)) for pair in zip(rows[-1]['cells'], values)]


def extract(code, spec):
    import pdfplumber
    rows = []
    with pdfplumber.open(RAW/spec['sha256']) as pdf:
        require(len(pdf.pages) == spec['pages'], 'Page count')
        for i, page in enumerate(pdf.pages):
            text = page.extract_text()
            number = spec['first_page'] + i
            require(text.splitlines()[-1] == str(number), 'Bad printed page')
            tables = page.extract_tables()
            if i == 0:
                require(text.splitlines()[0].endswith('類 ' + spec['label']) and
                        tables[0].pop(0) == HEAD, 'Bad header')
            if i == len(pdf.pages)-1:
                require('備註：' in text, 'Missing notes')
                notes = text.split('備註：')[1].rsplit('\n', 1)[0].strip()
            require(len(tables) == (0 if code == '16' and i == 3 else 1), 'Unaccounted page')
            if tables:
                add_page(rows, tables[0], number)
    require(len(rows) == spec['entries'], 'Incorrect row count')
    return rows, notes


def checked_names():
    with (CUR/'annex-names.csv').open(encoding='utf8', newline='') as handle:
        rows = list(csv.DictReader(handle, strict=True))
    names = {r['locator']: r for r in rows}
    require(len(names) == len(rows) == sum(f['entries'] for f in FILES.values()), 'Name register')
    return names


def reconcile(csv_rows):
    names = checked_names()
    lookup = {}
    for entry in csv_rows:
        r = entry['raw']
        code = CODES.get(r['類別'].split()[0])
        if code:
            key = (code, norm(r['中文品名']))
            require(key not in lookup, 'Ambiguous category and name')
            lookup[key] = entry
    staged, comparison = [], []
    for code, spec in FILES.items():
        rows, notes = extract(code, spec)
        for row in rows:
            ref = code + '-' + row['number']
            name = names.pop(ref)
            pdf_name, scope, restriction = row['cells']
            # 16-013 has an unclosed parenthesis in the actual source. Keep it verbatim.
            suffix = '（Propylene Glycol Ether of Methylcellulose' if ref == '16-013' else ''
            require(compact(pdf_name) == compact(name['zh']+name['en']+suffix), f'Name drift {ref}')
            entry = lookup.pop((code, norm(name['zh'])))
            raw = entry['raw']
            require(raw['類別'].endswith(spec['label']), 'Category mismatch')
            def compare(a, b):
                return compact(a) == compact(b)
            en = name['en'] + suffix
            if ref in ('16-031', '16-032', '16-033'):
                en = en[1:-1]
            fields = dict(english=compare(en, raw['英文品名']),
                          scope=compare(scope, raw['使用食品範圍及限量']),
                          restriction=compare(restriction, raw['使用限制']),
                          notes=compare(notes, re.sub(r'</?br\s*/?>', '', raw['類別說明'], flags=re.I)))
            comparison.append(dict(locator=ref, csv_position=entry['position'], record=entry['record'],
                pages=row['pages'], notes_page=spec['first_page']+spec['pages']-1, sha256=spec['sha256'],
                equal_after_formatting=fields, needs_review=True, effective_from=None, law_status='unknown'))
            staged.append(dict(locator=ref, pages=row['pages'], name=pdf_name, scope=scope,
                               restriction=restriction, notes=notes, csv_position=entry['position']))
    require(not lookup and not names, 'Unaccounted CSV/PDF rows')
    return staged, comparison


def main(paths):
    record_files(paths)
    rows = list(parse((RAW/PROFILE['csv']['sha256']).read_bytes(), 'csv'))
    staged, comparison = reconcile(rows)
    mismatches = Counter(k for row in comparison for k, v in row['equal_after_formatting'].items() if not v)
    dump(WORK/'annex.json', staged)
    report = dict(status='BLOCKED', csv_rows=len(rows), matched_by_category_and_zh=len(comparison),
                  without_pdf=len(rows)-len(comparison), format_differences_remaining=mismatches,
                  continued=[r['locator'] for r in comparison if len(r['pages']) > 1],
                  confirmed_legal_rows=0, rows=comparison)
    dump(QA/'annex.json', report)
    print({k:v for k,v in report.items() if k != 'rows'})
    for x in comparison:
        print(x['locator'], x['csv_position'], *(k for k,v in x['equal_after_formatting'].items() if not v))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('files', nargs='*', type=Path)
    main(parser.parse_args().files)
