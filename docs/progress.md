# V1.0 開發進度

## 2026-12-30（台灣）　1.0.0-rc.1　P01–P06

以 468a49f 為基準完成資料、檢索及驗收。台灣時間 2026-12-31 依使用者要求將原始碼 [030006f](https://github.com/dadasx/Food-Additives/tree/v1.0.0-rc.1) 和測試簽章 APK [發布為 GitHub 預發布版](https://github.com/dadasx/Food-Additives/releases/tag/v1.0.0-rc.1)。正式版仍為 BLOCKED，未提交商店。下載驗證見[建置報告](build-report.md)。

| 階段 | 變更與查核 | 結果 |
|---|---|---|
| P01 | 版本 10003，保留 SDK 26–36、Gradle Wrapper 和鎖版工具。兩個變體編譯、單元及 lint | 建置 PASS |
| P02 | Room 1、Seed、CatalogDao，保持 730 個 ID。分離 preview.3 範例與候選種子，交易更新、回滾、關聯完整性 | 核心 PASS |
| P03 | data/curated、tools/catalog、app/src/main/assets/catalog、data/reports。804 用途與條文，73 組有日期評估，文件對照、授權、分期及資料缺口詳見 [版本清冊](edition-rc1.md) | 32 項測試 PASS，逐條適用及獨立複核 BLOCKED |
| P04 | SearchSql、FTS4、IndexChecks、CatalogPerformanceTest。加入食品例子、含鈉及含磷、E/INS/TW/CAS、兩個糖精候選 | 已收錄項目 PASS，其餘對照不可推論 |
| P05 | Guide、Information、資源及 guide-ui 截圖流程。意見書、別名、法規原文、分類篩選、鍵盤及分欄 | 模擬器及主機測試見 [紀錄](test-report.md)，實機無障礙 NOT RUN |
| P06 | 兩個 APK、打包清單、裝置、來源、版本、封裝與真實 R8 測試 | PARTIAL，缺獨立複核、實機效能、正式 package id、通路及擁有者簽章 |

執行 Gradle exit 0，Debug 31、Release 25，lint 各零錯誤。資料 QA 及 APK 檢查 exit 0，edition.py --gate exit 2。版本 tw-49a943674e3c。檔案、指令、簽章與 SHA-256 見 [建置報告](build-report.md)，裝置及其他待驗收項目見 [驗收矩陣](acceptance.md)。下一步限 V1.0 正式發行前剩餘項目。

## 2026-12-30（台灣）　1.0.0-preview.3　食品作用與響應式介面

以 468a49f 工作樹為基礎。P01 沿用既有工具鏈，版本提高至 10002。P02 保留 Room schema 1 及穩定 ID，預覽用途按品項保存並連回來源。更新時核對內建檔，整批替換目錄前後皆做一致性驗證。

|階段|進度與驗證|
|---|---|
|P03|[食藥署 CSV](tw-od-license.md) 重新下載成功，與使用者檔案一致。[804 筆用途](uses.md)均有作用、食品或製程及定位。320 筆只有同類例子。正式來源、法規與健康證據審核仍受阻。|
|P04|tw-index-35a6585f，18 類、730 組名稱。依搜尋分頁讀取作用，篩選選中類別優先，詳情呈現其他分類。保留分期法規。|
|P05|[設計規範](../DESIGN.md)、[guide-ui](../.agents/skills/guide-ui/SKILL.md)、GuideTokens 與 Material 3 共用介面落地。窄窗單欄、寬窗清單與詳情，實際渲染並修正鍵盤、換行、選取色和對比。|
|P06|[建置](build-report.md)及[驗收](test-report.md)已留存。交付可安裝 Debug 預覽、原始碼、CSV、設計工具與報告。正式 V1.0 仍為 BLOCKED，未新增 GitHub 發布。|

下一步核對 20 筆名稱候選、121 筆範圍或限制差異與法規沿革，逐項審核用途和補充來源、補個別食品例子及常見 50 項證據、ADI、別名和國際編碼。正式設備驗收仍待執行。

## 2026-12-29（台灣）　P03　食藥署資料集頁面

468a49f 工作樹。第 01、02 項補件均收到。四頁 PDF 第 3 頁明列衛生福利部食品藥物管理署及政府資料開放授權條款第 1 版。已記錄 [InfoId 61 下載資源與來源](../data/curated/tw-od-9640.json)，更新[顯名草稿](tw-od-license.md)及補件清單。原 61_2.csv 七欄吻合，共 804 筆。仍需補下載日期及來源批次，或比對一份有日期的 CSV。上架、詮釋資料更新及品質檢測時間均不作為內容版次。第 03、04 項為法規全文及沿革。正式資料仍待審，未更動 App 或發布 APK。驗證見[測試紀錄](test-report.md)。

## 2026-12-28　P03　台灣開放資料授權補件

468a49f 工作樹。已收政府資料開放授權條款第 1 版及附件，整理[授權核對與顯名草稿](tw-od-license.md)。原 CSV 同批 804 筆。下一步核對資料集 9640 的提供機關、釋出名稱、年份、版本、授權及資源網址。正式資料審核維持 BLOCKED，驗證見 [測試紀錄](test-report.md)。本次僅更新文件與下載清單，未變更 APK。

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
