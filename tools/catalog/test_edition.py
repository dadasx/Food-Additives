"""Acceptance tests exercise the content distributed to both build variants."""
from collections import Counter
import csv
import json
import sqlite3
import unittest
from catalog import CUR, OUT, QA, RAW, sha, load
from edition import check_edition
from opinions import readings, snapshot


class EditionTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        disk=sqlite3.connect((OUT/'catalog.db').as_uri()+'?mode=ro',uri=True)
        try:
            disk.backup(self.db)
        finally:
            disk.close()

    def test_document_scope(self):
        check_edition(self.db)
        manifest=json.loads((OUT/'manifest.json').read_text())
        self.assertEqual(sha((OUT/'catalog.db').read_bytes()),manifest['sha256'])
        self.assertEqual(len(manifest['sources']),84)
        self.assertIn('INDEPENDENT_CONTENT_REVIEW',manifest['blockers'])
        self.assertEqual(self.db.execute("SELECT count(*) FROM source WHERE status='reviewed'").fetchone(),(84,))
        self.assertFalse(self.db.execute("SELECT 1 FROM catalog_meta WHERE key='preview' OR key LIKE 'use:%'").fetchone())
        originals=json.loads((QA/'preview-reconciliation.json').read_text())
        for row in originals:
            self.assertEqual((row['stable_id'],row['annex']),self.db.execute(
                'SELECT stable_id,source_record_key FROM additive a JOIN regulatory_rule r '
                'ON a.id=r.additive_id WHERE r.id=?',(row['position'],)).fetchone())

    def test_versioned_conditions(self):
        report=json.loads((QA/'annex-review.json').read_text())
        self.assertEqual(report['differences'],dict(same=683,format=84,wording=5,amendment=32))
        self.assertEqual(report['explained_names'],20)
        self.assertEqual(804,len({r['record'] for r in report['records']}))
        for field in ('raw_text','food_example_zh'):
            value=self.db.execute(f"SELECT {field} FROM food_use u JOIN regulatory_rule r ON u.id=r.id "
                                  "WHERE r.source_record_key='01-015'").fetchone()[0]
            self.assertIn('葡萄、柚',value)
            self.assertNotIn('葡萄柚',value)
        book=json.loads(self.db.execute("SELECT value FROM catalog_meta WHERE key='tw_changes'").fetchone()[0])
        self.assertEqual(Counter(x['date'] for x in book['entries']),{'2025-05-07':13,'2027-07-01':37})
        self.assertEqual({x['key'] for x in book['entries'] if x.get('early')},{'07-071','08-260'})
        self.assertEqual(len(book['entries']),sum(self.db.execute(
            "SELECT count(*) FROM regulatory_rule r JOIN additive a ON r.additive_id=a.id "
            "WHERE source_record_key=? AND stable_id=?",(x['key'],x['stableId'])).fetchone()[0] for x in book['entries']))

    def test_assessments(self):
        self.assertEqual(dict(self.db.execute('SELECT status,count(*) FROM adi_assessment GROUP BY status')),
                         dict(not_specified=32,numeric=30,unknown=4,withdrawn=6))
        self.assertIsNone(self.db.execute("SELECT * FROM adi_assessment WHERE status!='numeric' "
                                         "AND (low_decimal IS NOT NULL OR high_decimal IS NOT NULL)").fetchone())
        self.assertEqual(self.db.execute('SELECT count(DISTINCT c.additive_id),count(DISTINCT r.source_id) '
            'FROM evidence_claim c JOIN evidence_reference r ON c.id=r.claim_id '
            'JOIN food_use u ON u.additive_id=c.additive_id').fetchone(),(73,24))
        self.assertEqual(self.db.execute("SELECT high_decimal,unit,raw_text FROM adi_assessment "
            "WHERE source_id=18430").fetchone(),('500','mg/kg bw/day','0.5 g/kg bw'))
        self.assertIsNone(self.db.execute("SELECT 1 FROM adi_assessment WHERE source_id=19317").fetchone())
        self.assertEqual(self.db.execute("SELECT DISTINCT status FROM adi_assessment WHERE source_id=17594").fetchall(),
                         [('withdrawn',)])
        self.assertEqual(self.db.execute("SELECT count(*) FROM evidence_claim WHERE evidence_grade='A'").fetchone(),(0,))

    def test_independent_code_lists(self):
        self.assertEqual(dict(self.db.execute('SELECT scheme,count(*) FROM additive_identifier GROUP BY scheme')),
                         dict(TW=804,INS=70,E=73,CAS=5))
        for m in load('identities'):
            ids=dict(self.db.execute("SELECT scheme,value FROM additive_identifier i JOIN food_use u "
                "ON i.additive_id=u.additive_id WHERE u.id=? AND scheme IN ('INS','E')",(m['position'],)))
            self.assertEqual(m['e'],ids['E'])
            self.assertEqual(m['ins'],ids.get('INS'))
        self.assertEqual(self.db.execute("SELECT count(*) FROM additive_identifier WHERE scheme='E' AND value='954'").fetchone(),(2,))
        self.assertIsNone(self.db.execute("SELECT 1 FROM additive_identifier WHERE value='465'").fetchone())

    def test_changes_fail_closed(self):
        for statement in ["DELETE FROM food_use WHERE id=7","DELETE FROM evidence_reference",
                          "UPDATE source SET license_note=NULL","UPDATE food_use SET explanation_zh='TEST' WHERE id=3",
                          "UPDATE regulatory_rule SET status='permitted_with_conditions' WHERE id=2"]:
            with self.assertRaises(ValueError),self.db:
                self.db.execute(statement)
                check_edition(self.db)

    def test_reproducible_ledger(self):
        for name,digest in load('edition-review')['files'].items():
            if name.startswith('data/normalized/'):
                continue
            self.assertEqual(digest,sha((CUR.parents[1]/name).read_bytes()),name)
        for name,n in [('annex-review',804),('amendment-dates',50),('assessments',73)]:
            with (QA/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
                data=list(csv.reader(f))
            self.assertEqual(n+1,len(data))
            self.assertTrue(all(len(row)==len(data[0]) for row in data))

    @unittest.skipUnless((RAW/load('edition-sources')['links']['law']['sha256']).is_file(), 'Requires local source cache')
    def test_original_texts(self):
        from annex_review import verify_site
        from opinions import verify_codes
        profile=load('edition-sources')
        self.assertEqual(24,len(readings(profile)))
        verify_codes(profile)
        verify_site({k:snapshot(profile['links'][k]).decode() for k in ('law','history','copy')})
        for doc in profile['law'].values():
            snapshot(doc)
