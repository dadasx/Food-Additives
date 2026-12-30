"""Reconcile 2025-05-07 L0040084 with InfoId 61 without treating a CSV as legislation."""
from collections import Counter
import csv
import html
import json
import re
import unicodedata
from catalog import RAW, ROOT, QA, load, require, dump, sha

# Each exception is tied to the pinned PDF and exact CSV record, never fuzzy matched across editions.
NAMES = {
    '01-005': '中文品名相同。附表拼作 Sdoium，CSV 為 Sodium。保留兩種原文。',
    '01-020': '附表括號內有非文字字形。依主名雙十二烷基硫酸硫胺明及英文定位，不補寫缺字。',
    '07-082': '英文外括號、跨行連字號不同。以中文主名及英文詞核對。',
    '08-024': '維生素 E 與 d-α 的換行位置不同。僅對應濃縮乙酸酯這一列。',
    '09-034': '合成番茄紅素英文的括號範圍不同。',
    '11-045': '中文 5 後的直引號與彎引號差異。'
}
for key in '01-007 01-010 01-011 01-012 01-014 02-003 08-323'.split():
    NAMES[key] = '主名一致，英文詞內連字號或斷行不同。'
for key in '07-033 13-015'.split():
    NAMES[key] = '對照表的新舊英文分別使用 Trisodium Phosphate 及 Sodium Phosphate, Tribasic。查詢時保留兩名。'
for key in '07-092 11a-018'.split():
    NAMES[key] = '麥芽糖醇糖漿在附表另列氫化葡萄糖漿，保留別名與主名。'
for key in '08-012 08-013 08-029'.split():
    NAMES[key] = '附表主名標明 L 型並在括號內列出 CSV 名稱。僅在此列對應，不擴及其他異構物。'

WORDS = {
    '01-001': '附表寫煮熱豆，類別備註定義煮熟豆。保留原字，具體食品請向主管機關核實。',
    '01-002': '附表寫煮熱豆，類別備註定義煮熟豆。保留原字，具體食品請向主管機關核實。',
    '01-015': '附表列葡萄、柚，CSV 寫葡萄柚。以附表的外敷紙張規定為準，切勿將兩者當成同一範圍。',
    '01-020': '附表用量基準拼作 Laurylsulfat，CSV 為 Laurylsulfate。採原文字樣，不作換算。',
    '11-045': '附表用各種食品，CSV 用各類食品。保留附表原文。'
}

def compact(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', s))

def strip_format(s):
    t = compact(s).replace('\uf06d', 'μ').replace('。。', '。').replace('以下.2.', '以下。2.')
    return re.sub(r'(\d)、本品', r'\1.本品', t).rstrip('。')

def crosscheck(rows, staged, changes):
    expected = load('law-candidates')
    require(set(expected) == set(NAMES), 'Unexpected edition of the name exceptions')
    evidence = []
    for m in staged:
        key, pos, eq = m['locator'], m['csv_position'], m['equal']
        entry = rows[pos-1]
        raw = entry['raw']
        require(entry['record'] == m['record'] and (eq['name'] or expected.get(key)==pos), 'Unexpected record '+key)
        if eq['scope'] and eq['restriction']:
            action, decision = 'same', ''
        elif key in changes:
            action, decision = 'amendment', '依修正對照表及第 4 條拆分時點。'+changes[key]['reason']
        elif (strip_format(m['scope']) == strip_format(raw['使用食品範圍及限量'])
              and strip_format(m['restriction']) == strip_format(raw['使用限制'])):
            action, decision = 'format', '句尾、列點符號或微克字形差異。保留附表數值、單位及條件。'
        else:
            require(key in WORDS, 'Unresolved wording '+key)
            action, decision = 'wording', WORDS[key]
        evidence.append(dict(annex=key,position=pos,record=m['record'],pages=m['pages'],name=NAMES.get(key,''),
                             scope=action,decision=decision,notes_match=eq['notes'],
                             text_digest=sha(json.dumps([m[k] for k in ('name','scope','restriction','notes')]).encode())))
    counts = Counter(i['scope'] for i in evidence)
    require(counts == dict(same=683,format=84,amendment=32,wording=5), 'Recheck legal reconciliation '+str(counts))
    require(len(set(r['record'] for r in evidence))==804, 'Missing rows')
    return evidence

def verify_site(doc):
    notice = load('tw-notice')
    law = compact(html.unescape(re.sub('<[^>]+>', '', doc['law'])))
    for i, s in notice['articles'].items():
        require(compact(s) in law, 'Changed article '+i)
    require('民國114年05月07日' in law and '民國116年07月01日' in law, 'Check effective date')
    history = compact(doc['history'])
    require('1141300255號' in history and '1121301321號' in history, 'Law history')
    require('114.05.07' in compact(doc['copy']), 'Wrong statement')
    return notice

def export(rows, staged, changes):
    records = crosscheck(rows, staged, changes)
    summary = dict(rows=len(records), exact_name=sum(not r['name'] for r in records),
                   explained_names=sum(bool(r['name']) for r in records), differences=Counter(r['scope'] for r in records),
                   source='附表一與第 4 條，CSV 僅作交叉比對', records=records)
    dump(QA/'annex-review.json', summary)
    with (QA/'annex-review.csv').open('w', encoding='utf-8-sig', newline='') as f:
        out = csv.writer(f)
        out.writerow(['附表一編號','PDF 頁','CSV 筆','CSV 品名','附表一品名','品名核對','範圍核對','決定','附表範圍','附表限制','CSV 範圍','CSV 限制','類別備註'])
        for m, r in zip(staged, records, strict=True):
            raw = rows[r['position']-1]['raw']
            out.writerow([r['annex'], '-'.join(map(str,r['pages'])),r['position'],raw['中文品名'],m['name'],
                          r['name'] or '相符', r['scope'],r['decision'],m['scope'].replace('\uf06d','μ'),m['restriction'],
                          raw['使用食品範圍及限量'],raw['使用限制'],'相符' if r['notes_match'] else '以附表為準'])
    return records
