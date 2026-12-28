# V1.0 開發進度

## 2026-12-28　v1.0.0-preview.2　條文比對與分期施行

依序沿用 P01 工具鏈、P02 Room schema 1，新增條文快照驗證。正式發布仍為 BLOCKED。原始碼、安裝包和報告對應 GitHub 預發布標籤 v1.0.0-preview.2。

|階段|實作與驗收|狀態|
|---|---|---|
|P03|tools/catalog/amendment.py 核對修正總說明、對照表、規定。50 個編號 150 欄比對，21/21 資料測試，5 份重建輸出位元一致|本批通過，正式資料閘 exit 2|
|P04|tw-index-3cbd3e9c，730 組雙語標籤，18 類，50 個編號連至 49 組標籤。保留分類、穩定 ID 及 FTS|既有查詢及分期邊界測試通過，別名及國際編碼未驗|
|P05|AmendmentPanels.kt、Amendments.kt、AmendmentReader.kt、資源及導覽。依製造日或進口日區分現行、尚未生效和歷史。品項可查原文頁碼與備註|Debug 主機 28/28，Release 主機 23/23|
|P06|建置、lint、兩個 APK 檢查，API 26 飛航下新裝及升級，裝置 5/5|預覽通過。Debug 使用測試憑證，未簽署 R8 不能直接安裝|

公開預覽版保留需要人工審核的狀態。下一階段仍為 P03。須核實後續修正、未確認的品名和規格、資料版本與授權，並審查 50 項常見用途與健康證據。裝置與正式簽章缺口詳見 [驗收矩陣](acceptance.md)。檔名與校驗碼詳見 [建置報告](build-report.md)，驗收命令與修正見 [測試報告](test-report.md)。

## 歷史紀錄　修正文件整合前

## 2026-12-28　V1.0 P03–P06　PARTIAL，正式發布 BLOCKED

1b55eed 工作樹。P01 與 P02 沿用現有工具鏈及 schema 1。原始資料來源、逐類結果及下列檢查的失敗與修正詳見 upload-report.md、test-report.md。兩個 APK 與 SHA-256、簽章及路徑見 build-report.md。原 GitHub 預發布未變動。

|階段|變更|驗收|
|---|---|---|
|P03|law.py、law_workbook.py、preview.py、data/curated、data/reports。兩附表共 36 檔，法條與施行說明另記轉錄|804 筆對帳，17/17。正式資料閘 exit 2，BLOCKED|
|P04|Debug SQLite 與內容版本 tw-index-876e038e|730 組 FTS，舊版 ID 及分類保留。別名與編碼審查待辦|
|P05|Information.kt、繁中資源、UploadFlowTest|附表定位、差異與分期提示及設定頁時間表。主機 Debug 23/23、Release 19/19|
|P06|IndexChecks、安裝、更新及套件驗證|建置與 lint exit 0，API 26 飛航 runner 5/5。Debug 已安裝，R8 未簽、正式庫空|

下一步仍為 P03。先核對 2025-05-07 修正前的附表一或對照表，確認 31 筆數字序列差異與其餘文字、20 筆候選、附表二未定位項目。另需資料集授權與版本及 50 筆常見用途、證據原始來源。

## 歷史紀錄　preview.1 及先前工程版

## 本次附件更新　2026-12-28　V1.0／P03–P06

建置基準 262b1a8，GitHub 預發布標籤 v1.0.0-preview.1。P01、P02 沿用既有專案、schema 1 與工具鏈。追加的資料核對及後續可獨立測試部分如下，正式發布狀態仍為 BLOCKED。

|階段|變更及驗收|狀態|
|---|---|---|
|P03|tools/catalog/annex.py、preview.py、catalog.py，data/curated 及 data/reports。61_2.csv 804 筆，PDF 配對 53 筆。Python 12/12，發布閘 exit 2|PARTIAL，正式資料 BLOCKED|
|P04|app/src/debug/assets/catalog、各變體 Visibility、CatalogDao、SearchSql。730 組附件名稱的 Debug FTS 索引，依名稱、部分詞及分類實測|PARTIAL，待正式實體、別名及識別碼|
|P05|Guide、Information、繁中資源，檢驗畫面返回、待審揭露、規格網址與來源。未連上遠端檔案|PARTIAL|
|P06|Seed、tools/check_apk.py、indexTest、testDebug、androidTest 及報告。兩變體離線建置 exit 0，主機 21/21、19/19，API 26 飛航重測 5/5。Debug 名稱索引非空，正式庫依舊為空|PARTIAL，發布 BLOCKED|

APK 位置、簽章及完整摘要見 build-report.md，輸入摘要、版本、未核實部分見 upload-report.md，驗收與實際命令見 test-report.md。下一步仍為 P03，核對附表一其餘各類、附表二、公告生效日、來源版本及再利用授權，逐項審核健康證據和編碼。

## 前次空庫測試紀錄（歷史）

2026-12-28，基準 262b1a8，開發中工作區，未提交。各階段 APK 為 app/build/outputs/apk/debug/app-debug.apk（debug 簽章，後續重建覆蓋），版號 1.0.0 (10000)。歷程與命令見 test-report.md，最終雜湊見 build-report.md。

## P01　PARTIAL
已放入兩份原始規格，建立 gradle/、app/、Compose 主題及最小 Activity、測試與 docs/toolchain.md。無正式資料。主機建置及啟動測試通過，裝置未連線。接續 P02。

## P02　PARTIAL
data/Entities.kt、CatalogDatabase、CatalogDao、Seed、app/schemas、DatabaseTest、SeedTest 已建立，含 FK、17 表、Room 內容交易、精確小數及來源。主機 4/4，裝置尚未驗證，等待 P03 資產。未加入示範食品。

## P03　BLOCKED
tools/catalog、data/curated、data/reports、assets/catalog 已建立。原始資料列數未知，0 筆已審核。未匯入 9640、法規及國際評估。unavailable-1 僅有空結構，嚴禁發布。需原始檔及證據審核。依使用者 P01–P06 要求繼續可獨立驗證部分，後續均保留資料驗收阻擋。

## P04　PARTIAL
domain/Search.kt、Dates.kt、data/SearchSql.kt、SearchTest.kt。真實 SQLite FTS4 路徑、編碼解析、濾條件、排名、分頁與惡意字串通過。未驗官方映射與全量延遲。接續 P05 驗證連續輸入。

## P05　PARTIAL
Guide、GuideViewModel、Information、繁中資源、Manifest 與 Compose 測試完成主機驗證。19/19；來源、詳情及使用者資料狀態缺真實快照。接續 P06 組裝與 API 26 安裝測試。

## P06　PARTIAL，發布 BLOCKED
完成 Debug、R8 未簽建置、兩變體主機驗收、API 26 飛航環境安裝、檢查 APK 及報告。P01 安裝、P02 原生 FK、P04 真實 FTS 及 P05 部分裝置驗收已在此階段補做。下載來源與生效日未核實，0 筆可用目錄，非空條件失敗。完整檔名與 SHA-256 見 build-report.md，其餘測項見 test-report.md、acceptance.md、performance.md。下一步回到 P03，取得 9640 原檔、法規附表與評估來源後對帳、審核、重建並重跑 P03–P06。正式發布前需確認 applicationId、授權、簽章與通路。
