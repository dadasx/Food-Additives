"""Export the visible preview notes from an existing bundled catalog, with attribution."""
import csv
from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import sqlite3

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / 'app/src/main/assets/catalog/catalog.db'
OUTFILE = ROOT / 'dist/rc/FoodAdditiveGuide-804.csv'
KINDS = {
    'tw': '台灣資料集列舉', 'ca': '加拿大列舉', 'us': '美國列舉',
    'process': '加工環節', 'class': '同類例子，無個別使用頻率資料'
}
HEADER = ['食藥署資料列', '中文品名', '英文品名', '分類', '作用', '例子性質', '食品或製程',
          '參考資料', '來源定位', '參考連結', '香氣參考', '判讀提醒', '原始資料顯名', '授權網址']
ATTRIBUTION = ('衛生福利部食品藥物管理署（2016 年上架）食品添加物使用範圍及限量暨規格標準資料集，'
               'InfoId 61，官方未列版號。此開放資料依政府資料開放授權條款 (Open Government Data License) '
               '進行公眾釋出，使用者於遵守本條款各項規定之前提下，得利用之。')


def records(db):
    sources = {key: (title, url) for key, title, url in db.execute('SELECT id,title,url FROM source')}
    query = "SELECT id,name_zh,name_en,value FROM additive JOIN catalog_meta ON key='card:'||stable_id"
    for key, name, en, notes in db.execute(query):
        for note in json.loads(notes):
            title, link = sources[note['source']]
            position = note['position']
            (locator,), = db.execute(
                "SELECT locator FROM content_reference WHERE additive_id=? AND source_id=? "
                "AND field_key='function' AND locator LIKE ?",
                (key, note['source'], f"%第 {position} 筆%"))
            odor = f"https://pubchem.ncbi.nlm.nih.gov/compound/{note['cid']}#section=Odor" if note.get('cid') else ''
            yield [position, name, en, note['label'], note['effect'], KINDS[note['kind']], note['example'],
                   title, locator, link, odor, '依所列資料整理。非使用頻率統計或准用判定。', ATTRIBUTION, 'https://data.gov.tw/license']


def export(target=OUTFILE):
    with closing(sqlite3.connect(CATALOG.as_uri() + '?mode=ro', uri=True)) as db:
        rows = sorted(records(db))
    if [r[0] for r in rows] != list(range(1, 805)):
        raise ValueError('Reconcile the current edition with the TFDA data before exporting')
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(HEADER)
        for row in rows:
            writer.writerow(["'" + str(v) if re.match(r'^[=+@\-\t\r]', str(v)) else v for v in row])
    with target.open(encoding='utf-8-sig', newline='') as f:
        result = list(csv.reader(f))
    if len(result) != len(rows) + 1 or any(len(row) != len(HEADER) for row in result):
        raise ValueError('Incomplete CSV')
    print(target.name, len(rows), len({(r[1], r[2]) for r in rows}), hashlib.sha256(target.read_bytes()).hexdigest())


if __name__ == '__main__':
    export()
