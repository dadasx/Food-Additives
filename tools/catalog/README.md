# 資料建置與追溯

從 repository root，使用 Python 3.12（sqlite3 必須支援 FTS4），先以 `./gradlew :app:kspDebugKotlin` 匯出 Room v1，再執行以下操作。

1. `python3 tools/catalog/snapshot.py TW-OD` 及 `python3 tools/catalog/snapshot.py TW-LAW`。對照頁面 metadata、下載格式及授權，使用 `python3 tools/catalog/snapshot.py TW-OD --resource "$URL"` 取得確認出現在頁面的網址。若網站動態呈現，人工核對後下載。下載存於 data/raw/ 的 SHA-256 路徑，history.jsonl 追加時間、URL、ETag。原文不隨程式散布。
2. `python3 tools/catalog/catalog.py --file "$FILE" --format csv --normalize-only`。可改 json，預期七欄 CSV 或 JSON 陣列；實際格式需核實，異動時拒絕匯入。查看 data/normalized/rows.json、data/reports/{ambiguity,reconciliation}.json，依列內容摘要加重複序號對帳。列號僅用於定位。
3. 於 data/curated/sources.json 以 Room source 欄名登錄人工查核文件，status 為 reviewed，含授權、文件版本、日期、定位 URL、SHA-256 與原檔。reviews.json 以 record 為鍵，預設 needs_review，rejected 需 reason。reviewed 需 reviewer、reviewed_at (UTC ms)、locator、entity_key（人工維護且不可重用）、kind、category_code、rules。可提供 canonical_zh、canonical_en、summary、function。每條 rule 需 locator、food_category_text、status，日期 effective_from、effective_to、published_date 使用 ISO 8601。未查證日期只能 unknown。無法拆解的條件保留原文。id-map.json 由工具追加，改名保留鍵。拆合需先審核歷史關係。
4. supplements.json 依 FK 順序提供資料表名稱到列陣列，採 schema 的欄名。白話用途要有 content_reference（field_key 為 function）。別名、編碼、ADI、注意事項、每則主張及 evidence_reference 僅收已逐項審核且有出處、定位及適用限制的資料。不由編碼猜另一套代碼。需要人工比對國際來源與法規附件，工具無法代替授權或專業判讀。
5. `python3 tools/catalog/catalog.py --file "$FILE" --format csv --cutoff "$DATE" --od-id "$OD" --law-id "$LAW" --gate`。日期為實際法律核查日，OD、LAW 為 source 整數主鍵。exit 2 表示仍有發布阻擋。人工核對 50 筆常見案例、法規、涵蓋率與 validation.json，清空程式檢查也不等同內容審核。禁止用未完成資產發布。
6. `python3 -m unittest discover -s tools/catalog -v`，再跑 Android 測試。使用 SQLite DELETE journal，FTS 於交易內重建。assets/catalog/manifest.json 存 db hash。只在完全無來源時可指定 `--unavailable --gate` 建空結構以驗證程式，不構成產品資料。generated_at 為建庫時刻，重建後摘要會變動。

## 附件的非發布索引

用 Python 3.12.14、pdfplumber 0.11.9（pdfminer.six 20251230）。APK 建置可使用已產生的資產。重作附件核對需要原始 61_2.csv 和附表一第 15、16、17 類各一份。僅在本機保存，原檔不加入版本控制。將下列 FILE、C15、C16、C17 設為本機檔案路徑。

```bash
python3 tools/catalog/catalog.py --file "$FILE" --format csv --normalize-only
python3 tools/catalog/annex.py "$FILE" "$C15" "$C16" "$C17"
python3 tools/catalog/preview.py
python3 -m unittest discover -s tools/catalog -v
python3 tools/catalog/catalog.py --file "$FILE" --format csv --gate
```

- annex-profile.json 固定本批摘要和版面。不同文件先另建來源設定及驗證規則。annex.py 可同時接收兩個重複檔，依內容去重。已快照後可不帶參數重跑。以 annex-names.csv 獨立轉錄核對品名，依類別與中文名唯一配對，印刷頁、跨頁和欄位要求見 upload-report.md。原文字串存於 data/normalized，不會公開。
- preview.py 僅寫 app/src/debug/assets/catalog，與 main 資產分開。preview-ids.json 將雙語標籤鍵對應隨機 UUID 與單調整數。附件的 53 筆預先指定於 annex-names.csv。這些是此索引的名稱群組，不能複製到正式 id-map.json 當作化學實體。改名或改版必須先人工決定 ID 延續。重建採固定的輸入收件時間為索引時間基準，非施行日。輸出 data/normalized/name-index.csv、data/reports/preview-*.json。
- gate 在本批應 exit 2，data/reports/validation.json 為未封裝的暫存審核庫，asset_written=false。未達門檻不替換 main。debug 覆寫的實際 manifest 及 QA 分別在 app/src/debug/assets/catalog/manifest.json、data/reports/preview-validation.json。正式資料就緒後需移除舊的 debug 索引覆寫並重跑完整驗收。
