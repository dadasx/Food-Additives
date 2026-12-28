"""Isolated, dated comparison of the 2025 TW amendment. No inference of permission."""
import json
import re
import sys
from pathlib import Path
import unicodedata

from catalog import RAW, QA, dump, load, require, sha
from law import NOTICE, WORK, snapshot

PROFILE = load('tw-20250507')
FILES = PROFILE['files']
NOW, LATER = PROFILE['revision'], PROFILE['deferred']
RENAME = {'07-033', '08-012', '08-013', '08-029', '11-016', '13-015'}
FLAVORS = {f'10-{n:03}' for n in [80,81,82,83,*range(91,99)]}
RETIRED = {'10-087', '10-088'}
CATEGORIES = {'07':'製造用劑等','08':'營養添加劑','10':'香料','11':'調味劑','13':'結著劑'}


def compact(s):
    # Preserve case (d and dl) and every separator and decimal digit.
    return ''.join(unicodedata.normalize('NFKC', s).split())


def body(s):
    # Symbol-font mu in 08-109 item 5 checked visually on rules p.5 and comparison p.10.
    s = re.sub(r'\s+', '', s.replace('\uf06d', 'μ'))
    require(not re.search('[\ue000-\uf8ff]', s), 'Unresolved glyph')
    s = re.sub(r'(?<=[0-9])(?=μg|mg|g/kg|g食)', ' ', s)
    return re.sub(r'(?<=。)(?=[1-9]\.)', '\n', s)


def pages(numbers):
    return '–'.join(str(i) for i in sorted({min(numbers),max(numbers)}))


def add_rows(rows, table, category, page):
    for number, *values in table:
        if number == '編號':
            continue
        if number:
            key = category+'-'+number
            require(re.fullmatch(r'\d{3}',number) and key not in rows, 'Duplicate amendment')
            rows[key] = dict(name='',scope='',limit='',pages=set())
        elif not any(values):
            continue
        row = rows[next(reversed(rows))]
        require(next(reversed(rows)).startswith(category+'-'), 'Wrong continuation')
        for col, value in zip(('name','scope','limit'),values,strict=True):
            if value:
                row[col] += value
                row['pages'].add(page)


def extract():
    import pdfplumber
    texts = {}
    before, after, rules = {}, {}, {}
    for label, spec in FILES.items():
        path = RAW/spec['sha256']
        require(sha(path.read_bytes())==spec['sha256'], 'Unexpected revision '+label)
        with pdfplumber.open(path) as pdf:
            require(len(pdf.pages)==spec['pages'], 'Unexpected page count')
            texts[label]=[]
            for page, p in enumerate(pdf.pages,1):
                texts[label].append(p.extract_text(y_tolerance=5))
                if label=='修正對照表' and 3<=page<=20:
                    # Read each column independently. Old and new cells break across pages differently.
                    for left,right,target in [(76,377,after),(384,685,before)]:
                        tables=p.crop((left,0,right,p.height)).extract_tables()
                        for index,table in enumerate(tables):
                            if len(table[0])==3 and page in (17,18):
                                continue  # old class-wide flavor notes, not additive rows
                            category=('07' if page==3 else '08' if page<16 or (page==16 and index==0)
                                      else '10' if page<=18 else '11' if page==19 else '13')
                            add_rows(target,table,category,page)
                if label=='修正規定' and page>=2:
                    for index,table in enumerate(p.extract_tables()):
                        category=('07' if (page,index)==(2,0) else '08' if page<8 or (page,index)==(8,0)
                                  else '10' if page<=10 else '11' if page==11 else '13')
                        add_rows(rules,table,category,page)
                p.close()
    require(len(rules)==50 and rules.keys()==after.keys() and len(before)==44 and
            before.keys()-rules.keys()==RETIRED and rules.keys()-before.keys()=={f'10-09{i}' for i in range(1,9)},
            'Unaccounted entry')
    for key,r in rules.items():
        for field in ('name','scope','limit'):
            require(compact(r[field])==compact(after[key][field]), f'{key} {field} disagrees')
    summary=compact(texts['修正總說明'][0])
    for term in ['第四條及第二條附表一修正總說明','磷酸鈉等十項','棕櫚蠟等三十二','香料十項','香料備註']:
        require(term in summary,'Wrong summary')
    statute=compact(texts['修正規定'][0])
    require(compact(NOTICE['articles']['4']) in statute and NOW==NOTICE['revision'] and LATER==NOTICE['deferred'],
            'Effective dates require review')
    return before, after, rules


def title_for(key, raw, previous=False):
    # Explicit bilingual display for changed names. Check every transcription against the PDF.
    names={
        '07-033':('磷酸鈉 · Sodium Phosphate, Tribasic','磷酸鈉 · Trisodium Phosphate'),
        '08-012':('抗壞血酸（維生素 C）· Ascorbic Acid (Vitamin C)',
                  'L-抗壞血酸（抗壞血酸、維生素 C）· L-Ascorbic Acid (Ascorbic Acid、Vitamin C)'),
        '08-013':('抗壞血酸鈉（維生素 C）· Sodium Ascorbate (Vitamin C)',
                  'L-抗壞血酸鈉（抗壞血酸鈉、維生素 C）· Sodium L-Ascorbate (Sodium Ascorbate、Vitamin C)'),
        '08-029':('抗壞血酸鈣（維生素 C）· Calcium Ascorbate (Vitamin C)',
                  'L-抗壞血酸鈣（抗壞血酸鈣、維生素 C）· Calcium L-Ascorbate (Calcium Ascorbate、Vitamin C)'),
        '11-016':('D&DL-酒石酸鈉 · D&DL-Sodium Tartrate','d & dl-酒石酸鈉 · d & dl-Sodium Tartrate'),
        '10-080':('脂肪酸類 · Fatty Acids','羧酸類 · Carboxylic acids'),
        '10-081':('高級脂肪族醇類 · Higher Aliphatic Alcohols','醇類 · Alcohols'),
        '10-082':('高級脂肪族醛類 · Higher Aliphatic Aldehydes','醛類 · Aldehydes'),
        '10-083':('高級脂肪族碳氫化合物類 · Higher Aliphatic Hydrocarbons',
                  '碳氫化合物類（烷類；烯類；萜烯）· Hydrocarbons (Alkanes; Alkenes; Terpenes)'),
    }
    names['13-015']=names['07-033']
    value=names[key][0 if previous else 1]
    require(compact(value.replace('·',''))==compact(raw), 'Name mismatch '+key)
    return value


def provisions(key, old, new):
    """Divide the changed text from rules that continue throughout the comparison."""
    limit=body(new['limit'])
    def text(value, restriction=limit):
        return body(value)+('\n'+restriction if restriction else '')
    s=new['scope']
    if key in RENAME or key in {'10-080','10-081','10-082','10-083'}:
        require(all(compact(old[k])==compact(new[k]) for k in ('scope','limit')), 'Scope drift')
        return dict(reason='品名修正',before=title_for(key,old['name'],True),
                    after=title_for(key,new['name']),common=text(s))
    if key in FLAVORS:
        require(old is None, 'Unexpected prior flavor')
        return dict(reason='香料分類調整',after=text(s))
    require(compact(old['name'])==compact(new['name']), 'Identity drift '+key)
    if key=='07-071':
        main,fruits=s.split('4.')
        require(not old['limit'] and '木瓜' in fruits and limit=='限用於表面處理。','Wax split')
        return dict(reason='水果及其他用途分期施行',early=text('4.'+fruits),
                    before=text(old['scope'],''),after=text(main))
    require(compact(old['limit'])==compact(limit), 'Restriction drift')
    if key=='08-109':
        same, added=s.split('5.')
        require(compact(old['scope'])==compact(same) and '早產兒' in added,'Selenite split')
        return dict(reason='新增早產兒食品用途',after=text('5.'+added),common=text(same))
    update={}
    prior=old['scope']
    if key=='08-260':
        s,added=s.split('2.')
        require('早產兒' in added,'Citrate split')
        update['early']=text('2.'+added)
    elif '2.' in s:
        s,common=s.split('2.')
        prior,other=prior.split('2.')
        require(compact(common)==compact(other),'Unchanged text drift '+key)
        update['common']=text('2.'+common)
    if '鎂' in new['name']:
        reason='鎂的使用限量'
    else:
        require('鉬' in new['name'] and '限供成人' in s, 'Unexpected scope '+key)
        reason='含鉬添加劑的使用範圍及限量'
    return dict(reason=reason,before=text(prior),after=text(s),**update)


def sources():
    for spec in sorted(FILES.values(),key=lambda f:f['id']):
        yield dict(id=spec['id'],authority='衛生福利部 · 使用者提供',jurisdiction='TW',
                   title=spec['file'],url=NOTICE['url'],document_version=PROFILE['order'],
                   published_date=NOW,retrieved_at=spec['received_at'],sha256=spec['sha256'],
                   language='zh-TW',document_kind='PDF',status='needs_review',
                   license_note='法規查證入口。依提供的公文比對，原檔未隨附，未確認後續修正。')


def attach(db, audit):
    before, after, rules=extract()
    annex={m['locator']:m for m in json.loads((WORK/'law-stage.json').read_text())}
    index={m['annex']:m for m in audit}
    result=[]
    notes={}
    def cite(aid,source,field,place):
        db.execute('INSERT OR IGNORE INTO content_reference(additive_id,source_id,field_key,locator) '
                   'VALUES(?,?,?,?)',(aid,source,field,place))
    for key,new in rules.items():
        entry=annex[key]
        require(all(compact(new[c])==compact(entry[a]) for c,a in
                    [('name','name'),('scope','scope'),('limit','restriction')]),'Annex drift '+key)
        row=index[key]
        aid=row['id']
        label=db.execute('SELECT name_zh FROM additive WHERE id=?',(aid,)).fetchone()[0]
        prev=before.get(key)
        require(any(compact(x['name']).lower().startswith(compact(label).lower())
                    for x in (prev,new) if x), 'Name check '+key)
        code=key[:2]
        notes[code]=re.sub(r'\n(?!\d+\.|\(\d+\))','',entry['notes'])
        changed=provisions(key,prev,new)
        compare_pages=pages(after[key]['pages'] | (prev['pages'] if prev else set()))
        rule_pages=pages(new['pages'])
        place=f'附表一 {key} · 對照表第 {compare_pages} 頁 · 修正規定第 {rule_pages} 頁'
        date=NOW if key in FLAVORS or key=='08-109' else LATER
        result.append(dict(key=key,stableId=row['stable_id'],label=label,category=CATEGORIES[code],
                           date=date,place=place,**changed))
        cite(aid,301,'summary','第 1 頁 · 第四條與第二條附表一修正重點')
        cite(aid,302,'comparison',f'第 1–2 頁 · 施行日期及適用基準，第 {compare_pages} 頁 · {key}')
        cite(aid,303,'enactment',f'第 1 頁 · 第四條，第 {rule_pages} 頁 · {key}')
    for key,row in index.items():
        if key.startswith('10-'):
            cite(row['id'],303,'flavor_note','第 10–11 頁 · 第 10 類香料備註')
    # This is a class-wide amendment. 087 and 088 have no verified one-to-one successor.
    # Thujones has a bitmap in the Chinese name. Keep the complete English name and disclose the gap.
    incomplete='(13) 酮（α與β） (Thujones，α and β)'
    require(notes['10'].count(incomplete)==1, 'Check Thujones glyph in original')
    notes['10']=notes['10'].replace(incomplete, '(13) Thujones，α and β（中文首字為圖像，見修正規定第 11 頁）')
    retired_labels={'10-087':'芳香族醇類 Aromatic Alcohols', '10-088':'芳香族醛類 Aromatic Aldehydes'}
    require(all(compact(before[k]['name'])==compact(retired_labels[k]) for k in RETIRED),'Old flavor name')
    prior='、'.join(k[-3:]+' '+retired_labels[k] for k in sorted(RETIRED))
    notes['10']+='\n\n對照表第 17 頁原列 '+prior+'。分類已調整，未推定一對一替代關係。'
    bundle=dict(revision=NOW,order=PROFILE['order'],notes=notes,entries=result,
                summary='本次修正涉及 10 項品名、32 項使用範圍、限量或限制，以及 10 項香料使用規定及香料備註。各組有重疊。')
    dump(QA/'amendment-20250507.json',dict(status='needs_review',files=FILES,old_rows=len(before),
         amended_rows=len(rules),old_flavor_codes=sorted(RETIRED),matched_fields=3*len(rules),
         rows=[{k:v for k,v in r.items() if k in ('key','stableId','date','place','reason')} |
               dict(additional_start=NOW if r.get('early') else None) for r in result]))
    return json.dumps(bundle,ensure_ascii=False,sort_keys=True,separators=(',',':'))


if __name__=='__main__':
    for filename in sys.argv[1:]:
        path=Path(filename)
        snapshot(path,FILES[path.stem]['sha256'])
    old,after,rules=extract()
    for key,row in rules.items():
        provisions(key,old.get(key),row)
    print('Validated',len(rules),'amendment rows')
