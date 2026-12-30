"""Educational notes for the unreviewed debug index only. No legal or health conclusions."""
from collections import Counter
import json
import re
import unicodedata

from catalog import CUR, QA, dump, load, require, sha

PROFILE = load('use-sources')
SOURCES = PROFILE['sources']
ODORS = load('use-odors')
KINDS = {'tw', 'class', 'process', 'ca', 'us'}
NUTRIENTS = set('維生素A 維生素B1 維生素B2 維生素B6 維生素B12 維生素C 維生素D 維生素E 維生素K3 菸鹼素 葉酸 鈣 鐵 鎂 鋅 銅 錳 L-胱胺酸 鉻 鉬 硒 乳酮糖 乳鐵蛋白 泛酸 鉀 硼 氟 碘 鎳 磷 矽 錫 釩'.split())
TRANSLATIONS = {'zeaxanthin': '玉米黃素', 'lutein': '葉黃素', 'lycopene': '番茄紅素',
                'genistein': '金雀異黃酮', 'L-Carnitine': '左旋肉鹼', 'β-胡蘿蔔素換算為維生素A': 'β-胡蘿蔔素'}


def read_rules():
    rules = {}
    for line in (CUR/'use-guide.psv').read_text().splitlines():
        if not line or line.startswith('#'):
            continue
        cat, numbers, effect, kind, example, ref = line.split('|')
        require(kind in KINDS and effect.strip() and example.strip(), 'Missing explanation')
        for interval in numbers.split():
            ends = interval.split('-')
            for n in range(int(ends[0]), int(ends[-1])+1):
                key = f'{cat}-{n:03}'
                require(key not in rules, 'Duplicate use '+key)
                rules[key] = (effect, kind, example, ref)
    return rules


def nutrient(raw, key):
    scope = unicodedata.normalize('NFKC', ''.join(raw['使用食品範圍及限量'].split()))
    name = raw['中文品名'].strip()
    # Use the nutrient in the official limit basis. A calcium salt may supply a different nutrient.
    match = re.search(r'其(.{1,26}?)之?(?:總含量|總量|含量|用量|每日)', scope)
    if '食鹽' in scope:
        label = '氟' if '家庭用食鹽' in scope else '碘'
        example = '完整包裝的家庭用食鹽' if label == '氟' else '食鹽'
    else:
        if match:
            label = match[1]
            require(label in NUTRIENTS or label in TRANSLATIONS, 'Check nutrient '+key+' '+label)
            label = TRANSLATIONS.get(label, label)
        else:
            label = name.split('（')[0].split(' (')[0].strip()
        if '特殊營養食品' in scope:
            example = '特殊營養食品'
            if '適用三歲以下幼兒之奶粉' in scope:
                example += '、適用三歲以下幼兒的奶粉'
            elif '標示有每日食用限量' in scope and '膠囊' not in scope:
                example += '、標示每日食用限量的食品'
        elif '膠囊狀' in scope and '錠狀' in scope:
            example = '標示每日食用限量的膠囊或錠狀食品'
        elif '一般食品' in scope:
            example = '一般食品的營養強化配方'
        elif '各類食品' in scope:
            return ('補充配方中不足的'+label, 'class', '早餐穀片、營養棒、即溶早餐飲品', 'F:Nutrients')
        else:
            raise ValueError('Check nutrient scope '+key)
    return ('增加食品中的'+label+'含量，調整營養組成', 'tw', example, 'TW:營養添加劑')


def attach(db, rows, audit):
    require(sha((CUR/'use-odors.json').read_bytes()) == SOURCES['P']['sha256'], 'Odor sources changed')
    rules = read_rules()
    index = {}
    counts = Counter()
    for entry, item in zip(rows, audit, strict=True):
        raw, key = entry['raw'], item['annex']
        require(entry['record'] == item['record'], 'Changed row order')
        cat = db.execute('SELECT id FROM category WHERE name_zh=?', (raw['類別'],)).fetchone()[0]
        effect, kind, example, ref = nutrient(raw, key) if key.startswith('08-') else rules.pop(key)
        source, location = ref.split(':', 1)
        sid = 1 if source == 'TW' else SOURCES[source]['id']
        note = dict(category=cat, label=raw['類別'].split(' ',1)[1], position=entry['position'],
                    effect=effect, kind=kind, example=example, source=sid)
        if key in ODORS:
            odor = ODORS[key]
            note.update(effect='調香時可帶出'+odor['aroma']+'，濃淡隨配方而變', cid=odor['cid'])
            db.execute('INSERT INTO content_reference(additive_id,field_key,source_id,locator) VALUES(?,?,?,?)',
                       (item['id'], 'odor', SOURCES['P']['id'], f"PubChem CID {odor['cid']} · {odor['title']} · Odor"))
        db.execute('INSERT INTO content_reference(additive_id,field_key,source_id,locator) VALUES(?,?,?,?)',
                   (item['id'], 'guide', sid, f"{note['label']} · CSV 第 {entry['position']} 筆 · {location}"))
        index.setdefault('use:'+item['stable_id'], []).append(note)
        counts[kind] += 1
    require(not rules and set(ODORS) <= {r['annex'] for r in audit}, 'Unused use rules '+str(rules.keys()))
    require(sum(counts.values()) == len(rows) == 804 and len(index) == 730, 'Incomplete usage notes')
    encoded = [(key, json.dumps(sorted(v, key=lambda x: x['category']), ensure_ascii=False, separators=(',', ':')))
               for key,v in sorted(index.items())]
    db.executemany('INSERT INTO catalog_meta VALUES (?,?)', encoded)
    digest = sha(json.dumps(encoded).encode())
    dump(QA/'use-guide.json', dict(status='needs_review',debug_only=True, notes=sum(counts.values()),
         names=len(index), multiple_categories=sum(len(v)>1 for v in index.values()), examples=counts,
         odor_descriptions=len(ODORS), sources=len(SOURCES), sha256=digest))
    return digest
