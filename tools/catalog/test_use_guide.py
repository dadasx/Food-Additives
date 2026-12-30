import json
import sqlite3
import unittest
from collections import Counter
from contextlib import closing
from catalog import QA, OUT, load, sha
from preview import DEST
from use_guide import ODORS, SOURCES, KINDS, read_rules


class UseGuideTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(f"file:{DEST/'catalog.db'}?mode=ro", uri=True)
        self.addCleanup(self.db.close)

    def test_complete_and_aligned(self):
        pairs = dict(self.db.execute("SELECT key,value FROM catalog_meta WHERE key LIKE 'use:%' ORDER BY key"))
        self.assertEqual(730, len(pairs))
        audit = json.loads((QA/'preview-reconciliation.json').read_text())
        category = dict(self.db.execute('SELECT id, name_zh FROM category'))
        counts = Counter()
        for entry in audit:
            rows = json.loads(pairs['use:'+entry['stable_id']])
            notes = [r for r in rows if r['position'] == entry['position']]
            self.assertEqual(1, len(notes))
            note = notes[0]
            self.assertTrue(note['effect'].strip() and note['example'].strip())
            self.assertIn(note['kind'], KINDS)
            self.assertEqual(note['label'], category[note['category']].split(' ', 1)[1])
            self.assertTrue(self.db.execute('SELECT 1 FROM additive_category WHERE additive_id=? AND category_id=?',
                                            (entry['id'], note['category'])).fetchone())
            self.assertTrue(self.db.execute("SELECT 1 FROM content_reference WHERE additive_id=? AND source_id=? "
                                            "AND field_key='guide' AND locator LIKE ?",
                                            (entry['id'], note['source'], f"%第 {entry['position']} 筆%")).fetchone())
            counts[note['kind']] += 1
        self.assertEqual(804, sum(len(json.loads(v)) for v in pairs.values()))
        self.assertEqual(804, len(audit))
        self.assertEqual(68, sum(len(json.loads(v)) > 1 for v in pairs.values()))
        report = json.loads((QA/'use-guide.json').read_text())
        self.assertEqual(counts, report['examples'])
        self.assertEqual(sha(json.dumps(list(pairs.items())).encode()), report['sha256'])

    def test_roles_and_limits(self):
        def notes(name):
            return json.loads(self.db.execute("SELECT value FROM catalog_meta m JOIN additive a ON m.key='use:'||a.stable_id "
                                              "WHERE a.name_zh=?", (name,)).fetchone()[0])
        self.assertEqual({'粘稠劑（糊料）','乳化劑'}, {n['label'] for n in notes('果膠')})
        self.assertIn('外包紙', notes('聯苯')[0]['example'])
        self.assertIn('不得殘留', notes('過氧化氫（雙氧水）')[0]['effect'])
        self.assertIn('葉酸', notes('L-5-甲基四氫葉酸鈣')[0]['effect'])
        self.assertIn('鮮味', notes('L-麩酸鈉')[0]['effect'])
        self.assertEqual('ca', notes('玉米糖膠')[0]['kind'])
        self.assertIn('香蕉', notes('乙酸異戊酯')[0]['effect'])
        self.assertTrue(all('mg' not in n['effect']+n['example'] for n in notes('棕櫚蠟')))

    def test_no_preview_in_release(self):
        with closing(sqlite3.connect(f"file:{OUT/'catalog.db'}?mode=ro",uri=True)) as db:
            self.assertIsNone(db.execute("SELECT 1 FROM catalog_meta WHERE key LIKE 'use:%'").fetchone())
            self.assertIsNone(db.execute("SELECT 1 FROM content_reference WHERE field_key IN ('guide','odor')").fetchone())
        for name in ('food_use','evidence_claim','regulatory_rule','adi_assessment'):
            self.assertIsNone(self.db.execute(f'SELECT 1 FROM {name}').fetchone())

    def test_sources(self):
        self.assertEqual(len(ODORS), self.db.execute("SELECT COUNT(*) FROM content_reference WHERE field_key='odor'").fetchone()[0])
        self.assertEqual(484, len(read_rules()))
        for source in SOURCES.values():
            self.assertEqual('needs_review', source['status'])
            self.assertTrue(source['url'].startswith('https://'))
            self.assertEqual(64, len(source['sha256']))
            self.assertTrue(self.db.execute('SELECT 1 FROM content_reference WHERE source_id=?',(source['id'],)).fetchone())
