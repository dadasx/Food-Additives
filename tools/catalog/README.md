# 資料建置與追溯

## 1.0.0-rc.1 成品流程

APK 建置直接使用 app/src/main/assets/catalog 的 catalog.db 及 manifest.json，Debug 與 Release 共用。data/curated/preview3 只作舊版穩定 ID、引用及分期資訊的鎖定輸入，未封裝。新管線依附表重建 food_use 與 regulatory_rule，鎖定逐項映射、摘要及日期。歷史匯入命令見下方，請勿用舊測試種子覆蓋本版。

驗收已交付資產並匯出清冊可執行以下指令。最後一行執行發行檢查，內容有效但仍有正式發行缺口時回傳 2。若預期失敗原因不同應立即調查。

```sh
python3 -m unittest discover -s tools/catalog -v
python3 tools/catalog/export_uses.py
python3 tools/catalog/export_review.py
python3 tools/catalog/edition.py --gate
```

若要從原始文件重建，使用 Python 3.12、支援 FTS4 的 SQLite、pdfplumber 0.11.9、lxml 6.1.1、Poppler pdftotext 25.03.0。原始附件和論文全文不隨程式分發。下列途徑只接受完全相同的回應，網頁或資料改版後應另作新版核對。

1. 以 data/curated/edition-sources.json 內 links、law 和 papers 的 url 下載對應快照。每件原始位元的 SHA-256 必須相符，存為 data/raw/ 下的摘要檔名。papers 使用 Europe PMC XML。另按 use-sources.json 和 use-odors.json 收錄原始回應，405 是氣味索引檔本身。歷史公文依 tw-20250507.json，詳見下方附件指令。初期 3 份附表及壓縮檔僅用於相關歷史測試。若未提供快照，相關原件測試會標為跳過，不能據此判定全部通過。
2. 執行 `python3 tools/catalog/law.py` 以 36 份原件和 CSV 產生 data/normalized/law-stage.json，逐項摘要需與 edition-review.json 相符。檔案包含原始段落，不要加入 Git。
3. 執行 `python3 tools/catalog/edition.py`，再執行上方四個命令。會核對附表各列、法規正文、來源雜湊、EFSA DOI 和摘要定位、EUR-Lex 標題、INS PDF 頁碼、TW 及文獻鍵值。只有候選資料庫能由本指令產生。正式發行門檻在 edition.py 的 BLOCKERS 及 docs/edition-rc1.md 明列，必須逐項保存新的查驗紀錄後才能修訂。
4. 版次的 generated_at 是固定文件核對時間，可相同環境重現。每次來源內容或條文變動都須重核，不能只更新摘要。SQLite 版本變更也可能改變資料庫位元。正式再審應比對來源事實、使用條件與測試紀錄。

## 通用匯入工具與既有歷史紀錄

下方是先前工作版與通用 `catalog.py` 的操作紀錄。現行輸入使用 `edition.py`。未通過的通用匯入在本版下只寫入 data/reports/staging 的摘要，不會取代本次 APK 的來源報告。

從 repository root，使用 Python 3.12（sqlite3 必須支援 FTS4），先以 `./gradlew :app:kspDebugKotlin` 匯出 Room v1，再執行以下操作。

1. `python3 tools/catalog/snapshot.py TW-OD` 及 `python3 tools/catalog/snapshot.py TW-LAW`。對照頁面 metadata、下載格式及授權，使用 `python3 tools/catalog/snapshot.py TW-OD --resource "$URL"` 取得確認出現在頁面的網址。若網站動態呈現，人工核對後下載。下載存於 data/raw/ 的 SHA-256 路徑，history.jsonl 追加時間、URL、ETag。原文不隨程式散布。
2. `python3 tools/catalog/catalog.py --file "$FILE" --format csv --normalize-only`。可改 json，預期七欄 CSV 或 JSON 陣列；實際格式需核實，異動時拒絕匯入。查看 data/normalized/rows.json、data/reports/{ambiguity,reconciliation}.json，依列內容摘要加重複序號對帳。列號僅用於定位。
3. 於 data/curated/sources.json 以 Room source 欄名登錄人工查核文件，status 為 reviewed，含授權、文件版本、日期、定位 URL、SHA-256 與原檔。reviews.json 以 record 為鍵，預設 needs_review，rejected 需 reason。reviewed 需 reviewer、reviewed_at (UTC ms)、locator、entity_key（人工維護且不可重用）、kind、category_code、rules。可提供 canonical_zh、canonical_en、summary、function。每條 rule 需 locator、food_category_text、status，日期 effective_from、effective_to、published_date 使用 ISO 8601。未查證日期只能 unknown。無法拆解的條件保留原文。id-map.json 由工具追加，改名保留鍵。拆合需先審核歷史關係。
4. supplements.json 依 FK 順序提供資料表名稱到列陣列，採 schema 的欄名。白話用途要有 content_reference（field_key 為 function）。別名、編碼、ADI、注意事項、每則主張及 evidence_reference 僅收已逐項審核且有出處、定位及適用限制的資料。不由編碼猜另一套代碼。需要人工比對國際來源與法規附件，工具無法代替授權或專業判讀。
5. `python3 tools/catalog/catalog.py --file "$FILE" --format csv --cutoff "$DATE" --od-id "$OD" --law-id "$LAW" --gate`。日期為實際法律核查日，OD、LAW 為 source 整數主鍵。exit 2 表示仍有發布阻擋。人工核對 50 筆常見案例、法規、涵蓋率與 validation.json，清空程式檢查也不等同內容審核。禁止用未完成資產發布。
6. `python3 -m unittest discover -s tools/catalog -v`，再跑 Android 測試。使用 SQLite DELETE journal，FTS 於交易內重建。assets/catalog/manifest.json 存 db hash。只在完全無來源時可指定 `--unavailable --gate` 建空結構以驗證程式，不構成產品資料。generated_at 為建庫時刻，重建後摘要會變動。

## 附件索引舊流程（preview.1）

用 Python 3.12.14、pdfplumber 0.11.9（pdfminer.six 20251230）。APK 建置可使用已產生的資產。重作附件核對需要原始 61_2.csv 和附表一第 15、16、17 類各一份。僅在本機保存，原檔不加入版本控制。將下列 FILE、C15、C16、C17 設為本機檔案路徑。

```bash
python3 tools/catalog/catalog.py --file "$FILE" --format csv --normalize-only
python3 tools/catalog/annex.py "$FILE" "$C15" "$C16" "$C17"
python3 -m unittest discover -s tools/catalog -v
python3 tools/catalog/catalog.py --file "$FILE" --format csv --gate
```

- annex-profile.json 固定本批摘要和版面。不同文件先另建來源設定及驗證規則。annex.py 可同時接收兩個重複檔，依內容去重。已快照後可不帶參數重跑。以 annex-names.csv 獨立轉錄核對品名，依類別與中文名唯一配對，印刷頁、跨頁和欄位要求見 upload-report.md。原文字串存於 data/normalized，不會公開。
- preview.py 僅寫 app/src/debug/assets/catalog，與 main 資產分開。preview-ids.json 將雙語標籤鍵對應隨機 UUID 與單調整數。附件的 53 筆預先指定於 annex-names.csv。這些是此索引的名稱群組，不能複製到正式 id-map.json 當作化學實體。改名或改版必須先人工決定 ID 延續。重建採固定的輸入收件時間為索引時間基準，非施行日。輸出 data/normalized/name-index.csv、data/reports/preview-*.json。
- gate 在本批應 exit 2，data/reports/validation.json 為未封裝的暫存審核庫，asset_written=false。未達門檻不替換 main。debug 覆寫的實際 manifest 及 QA 分別在 app/src/debug/assets/catalog/manifest.json、data/reports/preview-validation.json。正式資料就緒後需移除舊的 debug 索引覆寫並重跑完整驗收。


## 全批附表與法條摘要

目前的 preview.py 需要 61_2.csv 、食品添加劑使用範圍法規標準.7z 及三份修正 PDF，支援從新批重作舊三類驗證。下載原始碼後可使用已建立的 Debug 資產編譯及執行測試。沒有原件時三個原檔檢查會標記 skipped。完整重作使用 Python 3.12、pdfplumber 0.11.9、pdfminer.six 20251230、py7zr 1.1.0、Poppler pdftotext 25.03.0，另用 openpyxl 3.1.5 匯出私人核對表。ARCHIVE 和 FILE 分別指向原壓縮檔和 CSV。DOCS 為包含下列三個原始檔名的目錄。

```bash
python3 tools/catalog/law.py --archive "$ARCHIVE" --csv "$FILE"
python3 tools/catalog/amendment.py "$DOCS/修正總說明.pdf" "$DOCS/修正對照表.pdf" "$DOCS/修正規定.pdf"
python3 tools/catalog/preview.py
python3 -m unittest discover -s tools/catalog -v
python3 tools/catalog/law_workbook.py dist/law/annex-comparison.xlsx
python3 tools/catalog/catalog.py --file "$FILE" --format csv --gate
```

law.py 先驗 7z SHA-256，再核對 36 份檔案的相對位置、大小、摘要及頁數。快照齊備後無參數可重跑。preview.py 每次重作比對與舊批交叉檢查，依照 source、內容定位、名稱映射和分期表產生內容版本。產生時間以本次轉錄登記時刻為準。law-files.json 固定版面，law-candidates.json 為該批有差異的候選位置，不跨版本套用。tw-notice.json 是使用者的轉錄，配合 law.py 的 timeline() 按第 4 條逐次整理。不得用新檔替換既有雜湊或單獨改日期沿用例外。

輸出 law-audit.json 與 preview-validation.json 皆為待審。完整擷取資料在 data/normalized，原件在 data/raw。含文字的試算表只放在 dist/law。沒有原檔授權審核前不加入公開套件。正式資料閘若回傳 2，保留原有 main 資產。Debug 索引資料不可直接晉升為正式目錄。

amendment.py 針對 tw-20250507.json 登記的 PDF 版面核對摘要及頁數，逐欄比對後才產生條文。三份原件建立快照後可不帶參數。preview.py 將舊文、提前施行用途、未變更段落、修正內容依附表編號編入 Debug，更新 amendment-20250507.json。若換版、對照表欄位或頁碼改變須重新核對。預覽索引保留 needs_review，與 Release 隔離。

### preview.3 食品技術用途

使用已建立的原始檔雜湊快照執行 `python3 tools/catalog/preview.py`，接著執行 `python3 -m unittest discover -s tools/catalog -v`。只重建 APK 時可直接使用已提交的資料庫。資料源改版需重新核對 CSV 列雜湊和附表編號，不能套用舊編號自動核准。

`use-guide.psv` 以直線分隔分類、編號區間、作用、例子性質、場景、來源代碼與定位。TW 引用同一 CSV 的分類與範圍，F、U、M、E、W、P 及 C 加數字對應 `use-sources.json`。第八類由 `use_guide.nutrient` 明確取出營養素與食品形態。P 的雜湊為 `use-odors.json` 清冊值，各 CID 的原始查詢雜湊在清冊內。所有補充說明保留 needs_review。用途判讀與限制見 [docs/uses.md](../../docs/uses.md)。

使用 `python3 tools/catalog/export_uses.py` 從現有 Debug 資產輸出 `dist/uses/FoodAdditiveGuide-804.csv`。含 14 欄及原始資料顯名，按來源資料列排序並驗證完整性，無需連線或原始 PDF。
