import json
import sqlite3
import unittest
from collections import Counter

import amendment as change
from catalog import RAW, QA, sha
from preview import DEST


class AmendmentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with sqlite3.connect(f"file:{DEST/'catalog.db'}?mode=ro",uri=True) as db:
            cls.metadata = dict(db.execute('select key,value from catalog_meta'))
            cls.locations = db.execute('select stable_id,source_id,locator from content_reference '
                                       'join additive on additive_id=additive.id where source_id>=301').fetchall()
        db.close()
        cls.book = json.loads(cls.metadata['tw_changes'])
        cls.rows = {r['key']:r for r in cls.book['entries']}

    def test_provenance(self):
        self.assertEqual(self.metadata['amendment_sha256'],sha(self.metadata['tw_changes'].encode()))
        report = json.loads((QA/'amendment-20250507.json').read_text())
        self.assertEqual(report['matched_fields'],150)
        self.assertEqual(report['old_rows'],44)
        self.assertEqual(len(self.book['entries']),50)
        self.assertEqual(set(self.rows),{r['key'] for r in report['rows']})
        for key,r in self.rows.items():
            refs = [(src,loc) for uid,src,loc in self.locations if uid==r['stableId']]
            self.assertIn(301,dict(refs))
            self.assertEqual({src for src,loc in refs if key in loc},{302,303})
        self.assertIn('087 芳香族醇類',self.book['notes']['10'])
        self.assertIn('Thujones',self.book['notes']['10'])

    def test_phase_split(self):
        self.assertEqual(Counter(r['date'] for r in self.rows.values()),{'2025-05-07':13,'2027-07-01':37})
        self.assertEqual({k for k,v in self.rows.items() if 'early' in v},{'07-071','08-260'})
        self.assertEqual({k for k,v in self.rows.items() if v['date']=='2025-05-07'},change.FLAVORS | {'08-109'})
        wax = self.rows['07-071']
        self.assertIn('木瓜之水果，用量為200 mg/kg',wax['early'])
        self.assertIn('限用於表面處理',wax['early'])
        self.assertNotIn('水果',wax['after'])
        self.assertIn('1,200 mg/kg',wax['after'])
        self.assertNotIn('mg/kg',wax['before'])
        self.assertIn('20 μg',self.rows['08-109']['after'])
        self.assertNotIn('早產兒',self.rows['08-109']['common'])
        self.assertIn('40 mg',self.rows['08-260']['early'])

    def test_nutrient_limits_and_names(self):
        mg = [r for r in self.rows.values() if '鎂' in r['label']]
        mo = [r for r in self.rows.values() if '鉬' in r['label']]
        self.assertEqual((len(mg),len(mo)),(19,11))
        for row in mg:
            self.assertIn('總含量不得高於600 mg',row['before'])
            self.assertIn('用量不得高於350 mg',row['after'])
        for row in mo:
            self.assertIn('350 μg',row['before'])
            self.assertIn('限供成人',row['after'])
            self.assertIn('200 μg',row['after'])
        self.assertEqual(self.rows['13-015']['after'],self.rows['07-033']['after'])
        self.assertTrue(self.rows['11-016']['after'].startswith('d & dl-'))
        self.assertFalse(any('before' in r for k,r in self.rows.items() if k.startswith('10-09')))

    @unittest.skipUnless(all((RAW/s['sha256']).exists() for s in change.FILES.values()),'Private PDFs required')
    def test_pdf_fields(self):
        before,after,rules = change.extract()
        self.assertEqual(set(rules),set(self.rows))
        for key,row in rules.items():
            self.assertEqual(change.compact(row['scope']),change.compact(after[key]['scope']))
            for field,value in change.provisions(key,before.get(key),row).items():
                self.assertEqual(self.rows[key][field],value)
