"""Factual readings of dated EFSA opinions. Never infer an INS number from an E number."""
from collections import Counter
from datetime import date
import re
import unicodedata
import xml.etree.ElementTree as ET
from catalog import CUR, RAW, insert, check_supplement, require, sha, norm, load

CAS = {9:'11138-66-2', 139:'7758-09-0', 140:'7632-00-0', 141:'7757-79-1', 142:'7631-99-4'}
REVIEWER = 'Codex 文件核對，未經臨床審查'


def snapshot(meta):
    raw = (RAW/meta['sha256']).read_bytes()
    require(sha(raw)==meta['sha256'], 'Snapshot drift '+meta['url'])
    return raw


def readings(profile):
    results = {}
    for line in (CUR/'efsa-readings.psv').read_text().splitlines():
        if line.startswith('#') or not line:
            continue
        key, value, basis, topic, claim, population, exposure, reason, limits, section, anchor, grade = line.split('|')
        doc = profile['papers'][key]
        article = ET.fromstring(snapshot(doc))
        metadata = article.find('front/article-meta')
        require(metadata.findtext('article-id[@pub-id-type="doi"]')==doc['doi'], 'DOI drift')
        clean = lambda s: ' '.join(unicodedata.normalize('NFKC',s).split())
        abstract = clean(''.join(metadata.find('abstract').itertext()))
        require(anchor in abstract and doc['doi'].endswith('.'+key), 'Opinion locator '+key)
        status = 'numeric' if re.fullmatch(r'\d+(?:\.\d+)?',value) else value
        if status=='numeric':
            require(doc['adopted'] and anchor.startswith(('0.5 g/' if value=='500' else value+' ')),
                    'Numeric basis '+key)
        if doc['adopted']:
            require(date.fromisoformat(doc['adopted']) <= date.fromisoformat(doc['issued']), 'Opinion dates')
        require(key not in results, 'Duplicate reading')
        results[key] = dict(status=status,grade=grade,high=value if status=='numeric' else None,basis=basis,topic=topic,
                            claim=claim,population=population,exposure=exposure,reason=reason,limits=limits,
                            locator=doc['doi']+' · '+section, anchor=anchor)
    require(set(results)==set(profile['papers']), 'Unmapped opinion')
    return results


def add(db, profile, rows, audit, reviewed_at):
    facts = readings(profile)
    used = set()
    counts = Counter()
    for m in load('identities'):
        pos, key = m['position'], m['paper']
        base = audit[pos-1]
        require(m['record']==base['record']==rows[pos-1]['record'] and
                m['name']==rows[pos-1]['raw']['中文品名'], 'Identity drift')
        aid = base['id']
        require(aid not in used,'Multiple assessments for a label require a separate review')
        used.add(aid)
        entry = facts[key]
        doc = profile['papers'][key]
        source = 10000+int(key)
        def ref(field,sid,loc):
            insert(db,'content_reference',dict(additive_id=aid,field_key=field,source_id=sid,locator=loc))
        def identifier(scheme,value,sid,loc):
            item = dict(additive_id=aid,scheme=scheme,value=value,normalized_value=norm(value),source_id=sid)
            check_supplement('additive_identifier',item)
            insert(db,'additive_identifier',item)
            ref('code',sid,loc)
            counts[scheme]+=1
        def alias(name,sid,language):
            item=dict(additive_id=aid,alias=name,normalized_alias=norm(name),source_id=sid,language=language,kind='documented')
            check_supplement('additive_alias',item)
            insert(db,'additive_alias',item)
            counts['aliases']+=1
        identifier('E',m['e'],501,'231/2012 · E '+m['e']+' · '+m['e_title'])
        if m['ins']:
            require(m['ins_page'] and m['ins_page'] > 0, 'Missing INS page')
            identifier('INS',m['ins'],502,f"INS {m['ins']} · PDF 第 {m['ins_page']} 頁")
        if pos in CAS:
            cas=CAS[pos]
            full=snapshot(doc).decode().replace('‐','-')
            require(cas in full, 'CAS locator '+str(pos))
            identifier('CAS',cas,source,'CAS · '+cas+' · '+doc['doi'])
        if pos==9:
            alias('黃原膠',502,'zh-Hant')
        if pos==707:
            alias('MSG',211,'en')
            alias('Sodium glutamate',211,'en')
            ref('alias',211,'附表二 § 11014 · 別名')
        if norm(m['e_title'])!=norm(rows[pos-1]['raw']['英文品名']) and pos not in (769,770):
            alias(m['e_title'],501,'en')
        for word,tag,note in [('SODIUM','contains_sodium','此條目對應含鈉的化合物。'),('PHOSPHATE','contains_phosphorus','此條目對應含磷的化合物。')]:
            if word in m['e_title'] or (word=='PHOSPHATE' and pos==417):
                insert(db,'attention_tag',dict(additive_id=aid,tag=tag,note_zh=note,source_id=501,
                    locator='E '+m['e']+' · '+m['e_title'],review_status='reviewed'))
                counts[tag]+=1
        if pos==770:
            insert(db,'attention_tag',dict(additive_id=aid,tag='contains_sodium',note_zh='此條目為糖精鈉鹽。',
                source_id=501,locator='E 954 · Sodium saccharin',review_status='reviewed'))
            counts['contains_sodium']+=1
        # The claim concerns the published assessment under specified conditions, not safety of a substance.
        grade = entry['grade']
        insert(db,'evidence_claim',dict(id=aid,additive_id=aid,topic=entry['topic'],claim_zh=entry['claim'],
               evidence_grade=grade,reason_zh=entry['reason'],study_type='EFSA 綜合評估',population=entry['population'],
               exposure=entry['exposure'],limitations=entry['limits'],reviewer=REVIEWER,
               reviewed_at=reviewed_at,review_status='reviewed'))
        insert(db,'evidence_reference',dict(claim_id=aid,source_id=source,locator=entry['locator'],relevance='該次評估摘要與結論'))
        counts['evidence']+=1
        if not doc['adopted']:
            continue
        high=entry['high']
        status=entry['status']
        text=({'not_specified':'本次評估認為不需訂定數值 ADI。','withdrawn':'本次評估撤回原暫定群組 ADI。',
               'unknown':'此處沒有可採用的數值。'}.get(status) or f'{high} mg/kg 體重／日')
        record=dict(additive_id=aid,authority='EFSA',status=status,high_decimal=high,chemical_basis=entry['basis'],
                    unit='mg/kg bw/day' if high else None,assessment_date=doc['adopted'],population=entry['population'],
                    raw_text=entry['anchor'] if high else text,interpretation_zh=text+' '+entry['limits'],
                    source_id=source,locator=entry['locator'])
        check_supplement('adi_assessment',record)
        insert(db,'adi_assessment',record)
        counts[status]+=1
    return counts


def verify_codes(profile):
    """Require independent code and page anchors in both official lists."""
    import subprocess
    from lxml import html
    eu=html.fromstring(snapshot(profile['links']['eu']),parser=html.HTMLParser(encoding='UTF-8'))
    titles={}
    for line in eu.xpath('//span[@class="oj-bold"]'):
        text=' '.join(unicodedata.normalize('NFKC',line.text_content()).split())
        found=re.match(r'E (\d+[a-zA-Z]?(?:\s*\([ivxIVX]+\))?)\s+(.+)',text)
        if found:
            titles[norm(found[1]).replace(' ','')]=found[2]
    pdf=snapshot(profile['links']['codes.pdf'])
    pages=subprocess.run(['pdftotext','-layout','-enc','UTF-8','-','-'],input=pdf,
                         capture_output=True,check=True).stdout.decode().split('\f')
    for m in load('identities'):
        require(titles.get(m['e'])==m['e_title'],'EU code anchor '+m['e'])
        if m['ins']:
            lines=pages[m['ins_page']-1]
            numbers=re.findall(r'^ *(\d+[a-zA-Z]?(?: *\([ivxIVX]+\))?) +',lines,re.M)
            require(m['ins'] in {norm(n).replace(' ','') for n in numbers},'INS anchor '+m['ins'])
