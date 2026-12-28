import json
import unittest
from collections import Counter
from datetime import date

import law
from catalog import RAW, QA, legal_state, sha
from annex import PROFILE


class LawTest(unittest.TestCase):
    def test_names_are_not_prefixes(self):
        row = {'中文品名':'核黃素磷酸', '英文品名':'Riboflavin Phosphate'}
        self.assertTrue(law.same_name('核黃素磷酸（Riboflavin\nPhosphate）',row))
        self.assertFalse(law.same_name('核黃素磷酸鈉 Riboflavin Phosphate, Sodium',row))

    def test_section_boundary(self):
        pages = ['§ 11-1-001\n§ 07087\nD-山梨醇\n規格標準同§ 07087\n§ 11-1-015\n468', '甘草酸銨']
        sections = list(law.sections('11a', pages))
        self.assertEqual([h['in_category'] for h in sections],[True,False,True])
        self.assertEqual([h['heading'] for h in sections],['D-山梨醇','D-山梨醇','甘草酸銨'])
        self.assertEqual(sections[-1]['pages'],[1,2])

    def test_schedule(self):
        events = law.timeline()
        self.assertEqual(len({e['revision'] for e in events}),10)
        self.assertEqual(len(events),15)
        self.assertEqual(Counter(e['effective'] for e in events if e['revision']=='2025-05-07'),
                         {'2025-05-07':4,'2027-07-01':1})
        self.assertEqual([e['effective'] for e in events if e['revision']=='2022-03-10'],
                         ['2022-03-10','2023-01-01'])
        for event in events:
            self.assertGreaterEqual(date.fromisoformat(event['effective']), date.fromisoformat(event['revision']))
        deferred = events[-1]['effective']
        self.assertEqual(legal_state('unknown',deferred,None,date(2027,6,30)), 'not_yet_effective')
        self.assertEqual(legal_state('unknown',deferred,None,date(2027,7,1)), 'unknown')
        for place, ex in law.NOTICE['exceptions'].items():
            m = dict(locator=place, scope=ex['scope'], equal=dict(name=True))
            with self.assertRaises(ValueError):
                law.notice_links(m,ex['name'])

    def test_snapshot_register(self):
        report = json.loads((QA/'law-audit.json').read_text())
        self.assertEqual(report['archive_sha256'], law.ARCHIVE['sha256'])
        rows = report['records']
        self.assertEqual(sorted(r['csv_position'] for r in rows),list(range(1,805)))
        self.assertEqual(len({r['record'] for r in rows}),804)
        self.assertTrue(all(r['status']=='needs_review' and r['law_status']=='unknown'
                            and r['effective_from'] is None for r in rows))
        self.assertEqual(len(law.FILES),36)
        self.assertEqual(sum(s['pages'] or 0 for s in law.FILES.values()),730)
        by_ref = {r['locator']:r for r in rows}
        self.assertEqual(len(by_ref),804)
        self.assertEqual(sum(all(r['equal'].values()) for r in rows),620)
        self.assertEqual(sum(r['spec_match'] for r in rows),407)
        self.assertEqual(report['scope_or_restriction_differences'],121)
        self.assertEqual(by_ref['15-001']['spec'],dict(section='15001',pages=[]))
        self.assertEqual(by_ref['11a-015']['spec']['pages'],[21,22])
        self.assertFalse(by_ref['01-020']['equal']['name'])
        self.assertFalse(by_ref['01-020']['spec_match'])
        self.assertFalse(by_ref['03-017']['spec_match'])
        self.assertEqual(by_ref['08-260']['printed_pages'],[85,86])
        self.assertTrue(all(not r['notices'] for r in rows if r['locator'].startswith('11a-')))
        self.assertTrue(all('2027' not in ''.join(r['notices']) for r in rows if r['locator'].startswith('10-')))
        self.assertEqual(sum('早產兒' in ''.join(r['notices']) for r in rows),2)
        self.assertEqual(sum('2023-01-01' in ''.join(r['notices']) for r in rows),3)

    @unittest.skipUnless(all((RAW/s['sha256']).exists() for s in law.FILES.values()), 'Private originals required')
    def test_originals(self):
        for f in [law.ARCHIVE, PROFILE['csv'], *law.FILES.values()]:
            self.assertEqual(sha((RAW/f['sha256']).read_bytes()),f['sha256'])
        rows, m = law.audit()
        self.assertEqual(len(rows),len(m))
        self.assertEqual(sum(1 for r in m if r['spec_match'] and not r['equal']['name']),0)
        self.assertEqual(sum(len(r['pages'])>1 for r in m),92)
