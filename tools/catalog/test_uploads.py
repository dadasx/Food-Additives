import csv
import json
import sqlite3
import unittest
from collections import Counter
from annex import PROFILE, FILES, add_page, reconcile, record_files
from catalog import QA, RAW, FIELDS, parse, validate, sha, OUT
from preview import BASE, DEST, pdf_link, name_key


class UploadTest(unittest.TestCase):
    def test_bad_csv_width(self):
        with self.assertRaises(ValueError):
            list(parse((','.join(sorted(FIELDS))+'\na,b,c,d,e,f\n').encode(),'csv'))

    def test_continuation(self):
        rows = []
        add_page(rows, [['023','A','B','']], 132)
        add_page(rows, [['','C','D','E'], ['024','F','G','']], 133)
        self.assertEqual(rows[0]['cells'], ['A\nC','B\nD','E'])
        self.assertEqual(rows[0]['pages'], [132,133])
        for bad in ([['','','','a']], [['024','a','b','c']], [['025','a','b']]):
            with self.assertRaises(ValueError):
                add_page(rows, bad, 136)

    def test_pdf_paths(self):
        def link(path):
            return pdf_link({'規格':BASE+path,'中文品名':'玉米糖膠'})
        good='687\\12017玉米糖膠Xanthan Gum.pdf'
        self.assertEqual(link('687\\12017玉米糖膠Xanthan Gum.doc@@@'+good),link(good))
        self.assertIn('%20',link(good))
        for path in ['687/a.pdf', '687/玉米糖膠.doc', '687/../玉米糖膠.pdf', '687/玉米糖膠%2f.pdf',
                     '687/玉米糖膠?.pdf', '687/玉米糖膠.pdf@@@688/玉米糖膠.pdf','https://example.org/玉米糖膠.pdf']:
            self.assertIsNone(link(path))

    def test_preserve_different_labels(self):
        def key(en):
            return name_key({'中文品名':'TEST','英文品名':en})
        self.assertNotEqual(key('label'),key('label (variant)'))
        self.assertEqual(key('Test'),key('（Test）'))

    def test_index_and_isolation(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        with sqlite3.connect(f"file:{DEST/'catalog.db'}?mode=ro",uri=True) as original:
            original.backup(db)
        original.close()
        self.assertEqual(validate(db, name_preview=True),730)
        with self.assertRaisesRegex(ValueError,'Unreviewed content'):
            validate(db)
        self.assertEqual(db.execute("SELECT count(*) FROM additive_category").fetchone()[0],804)
        self.assertEqual(db.execute("SELECT count(*) FROM category").fetchone()[0],18)
        self.assertEqual(db.execute("SELECT count(*) FROM content_reference WHERE field_key='annex_name'").fetchone()[0],784)
        self.assertEqual(db.execute("SELECT count(*) FROM content_reference WHERE field_key='annex_candidate'").fetchone()[0],20)
        self.assertEqual(db.execute("SELECT count(*) FROM content_reference WHERE field_key='spec_section'").fetchone()[0],407)
        self.assertEqual(db.execute("SELECT count(*) FROM source WHERE status='needs_review'").fetchone()[0],41)
        self.assertEqual(db.execute("SELECT count(*) FROM content_reference WHERE field_key='annex_name' "
                                    "AND source_id IN (116,117,118)").fetchone()[0],53)
        self.assertNotEqual(sha((OUT/'catalog.db').read_bytes()),sha((DEST/'catalog.db').read_bytes()))
        self.assertNotIn('preview',json.loads((OUT/'manifest.json').read_text()))
        db.execute("UPDATE additive SET kind='group' WHERE id=1")
        with self.assertRaises(ValueError):
            validate(db,name_preview=True)

    @unittest.skipUnless((RAW/PROFILE['csv']['sha256']).exists(), 'Provide private uploads for cross-check')
    def test_original_files(self):
        record_files([])
        rows = list(parse((RAW/PROFILE['csv']['sha256']).read_bytes(), 'csv'))
        self.assertEqual(len(rows),804)
        self.assertEqual(len(set(e['record'].split('-')[0] for e in rows)),804)
        staged, matches = reconcile(rows)
        self.assertEqual(Counter(x['locator'].split('-')[0] for x in staged),{'15':2,'16':32,'17':19})
        self.assertEqual([x['locator'] for x in matches if len(x['pages'])>1],['16-023','17-009','17-017'])
        self.assertTrue(all(all(x['equal_after_formatting'].values()) for x in matches))
        self.assertTrue(all(x['law_status']=='unknown' and not x['effective_from'] for x in matches))
        self.assertEqual(sum(bool(pdf_link(x['raw'])) for x in rows),435)
        report=json.loads((QA/'preview-reconciliation.json').read_text())
        self.assertEqual([r['record'] for r in report],[r['record'] for r in rows])
        self.assertEqual(len(set(x['stable_id'] for x in report)),730)
