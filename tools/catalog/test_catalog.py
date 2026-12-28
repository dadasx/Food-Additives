import csv,io,json,sqlite3,unittest
from catalog import FIELDS,parse,prepare,rebuild,schema,tokens,validate

class PipelineTest(unittest.TestCase):
    def test_csv_json_reconciliation(self):
        row=dict.fromkeys(FIELDS,'TEST, "quote"\nnext')
        out=io.StringIO()
        writer=csv.DictWriter(out,fieldnames=sorted(FIELDS))
        writer.writeheader()
        writer.writerows([row,row])
        csvrows=list(parse(out.getvalue().encode('utf-8-sig'),'csv'))
        self.assertEqual(csvrows,list(parse(json.dumps([row,row]).encode(),'json')))
        self.assertEqual(len(prepare(csvrows,{},{})),1)
        self.assertNotEqual(csvrows[0]['record'],csvrows[1]['record'])
        self.assertTrue(all(x['status']=='needs_review' for x in csvrows))
    def test_schema_drift(self):
        for raw,kind in [(b'X,Y\n1,2','csv'),(b'[{"X":"Z"}]','json')]:
            with self.assertRaises(ValueError):
                list(parse(raw,kind))
    def test_index_transaction(self):
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        schema(db)
        with db:
            db.execute("INSERT INTO source(id,authority,jurisdiction,title,url,retrieved_at,language,document_kind,status) VALUES(1,'TEST','TEST','TEST','',1,'TEST','TEST','TEST')")
            db.execute("INSERT INTO additive(id,stable_id,name_zh,normalized_name,kind,review_status,is_active,primary_source_id) VALUES(1,'TEST','甲乙丙','甲乙丙','unknown','reviewed',1,1)")
            for _ in range(2):
                rebuild(db)
                self.assertEqual(validate(db),1)
                self.assertEqual(db.execute('SELECT rowid FROM additive_fts WHERE additive_fts MATCH ?',('b4e594e19',)).fetchall(),[(1,)])
        with self.assertRaises(ValueError),db:
            db.execute('DELETE FROM additive_fts')
            validate(db)
        self.assertEqual(validate(db),1)
    def test_supplementary_plane(self):
        self.assertIn('u20000',set(tokens('𠀀')))
    def test_legal_dates(self):
        from datetime import date
        from catalog import legal_state
        cutoff=date(2026,12,28)
        with self.assertRaises(ValueError):
            legal_state('permitted_with_conditions',None,None,cutoff)
        self.assertEqual(legal_state('unknown',None,None,cutoff),'unknown')
        self.assertEqual(legal_state('permitted_with_conditions','2026-12-29',None,cutoff),'not_yet_effective')
        self.assertEqual(legal_state('prohibited','2025-01-01','2025-12-31',cutoff),'historical')
    def test_reject_fabricated_defaults(self):
        from catalog import check_supplement
        for record in [dict(status='unknown',high_decimal='0'),dict(status='numeric',low_decimal=0.1)]:
            with self.assertRaises(ValueError):
                check_supplement('adi_assessment',record)
        with self.assertRaises(ValueError):
            check_supplement('regulatory_rule',dict(jurisdiction='TW'))
