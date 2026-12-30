# 效能與相容性

## 1.0.0-rc.1　2026-12-30（台灣）

CatalogPerformanceTest 在 Robolectric API 35 原生 SQLite 模式開啟兩個變體的成品資料庫，經由 CatalogRepository 搜尋。每輪 20 種查詢各 5 次，含中文、英文、別名、E、INS、CAS、TW、食品和未收錄子號。第一輪與再次查詢共用開啟的 Room 資料庫，分位數取排序後第 50、95 筆，排除鍵盤及 UI 防抖。每筆驗證結果與單頁上限。

| 變體 | 輪次 | p50 ms | p95 ms |
|---|---|---:|---:|
| Debug | 初輪 100 | 3.692 | 26.323 |
| Debug | 再次 100 | 2.224 | 20.776 |
| Release 單元測試 | 初輪 100 | 3.364 | 27.452 |
| Release 單元測試 | 再次 100 | 3.406 | 22.596 |

單元測試執行的是主機測試類別。初輪未在每次查詢前清除檔案系統快取，Release 單元測試亦未經裝置的 R8 執行路徑。上述數字只作回歸基準，無法據此宣告實機通過。Android 8 升級初測 am start -W 在 11,120 ms 回報 timeout，後續實際載入與儀器測試另驗。主機無 KVM，TCG 有系統服務逾時及跳幀，無法可靠推估裝置延遲。

兩份 APK 均小於 30 MB。4 GB 中階實機的 R8 冷啟動 p95 ≤ 2 秒、100 次冷暖查詢 p95 ≤ 150 ms、卡頓、耗電、實體 16 KB 核心安裝均為 NOT RUN。

## 2026-12-30（台灣）　preview.3

GuideUseQA，Android 8.0 API 26 x86，軟體模擬，480 × 800、240 dpi。首次系統啟動時 System UI 無回應，發生在安裝前，選擇等待後恢復。從 Android 設定啟用飛航模式，無預設網路下第一次安裝並啟動 Debug。ActivityManager 單次 Displayed +11s977ms。這是軟體模擬的首屏顯示時間，未量到可輸入時間。載入目錄 tw-index-35a6585f，1,916,928 bytes，730 組名稱、804 筆用途，App 內 SQLite 檢查正常。

更新測試採 Guide26FirstUpload，從 preview.2 目錄升級後 730 組 ID 與中英文名稱逐一相符。此次更新將經核對的快照附掛後，以 SQLite 交易複製並重建搜尋索引。未做速度提升幅度宣稱。兩台虛擬裝置及部分 Gradle 工作重疊執行，數據只供環境紀錄。實機冷啟動、各 100 筆暖冷查詢 p95、16 KB 核心實測與長時間效能仍為 NOT RUN。

## 早期工具鏈紀錄

- 主機為 Debian 13、4 CPU 配額、32 GiB RAM，無 KVM，API 26 x86 模擬器為 TCG 軟體執行。這個環境可檢查最低版本相容性，無法代表使用者實機速度。
- 初次 debug 安裝離線啟動，am start -W 在 12,246 ms 回報 timeout。logcat 隨後記錄 Displayed +38s700ms。樣本 1，僅反映該次虛擬機顯示，未量到可輸入時刻。未以此換算 p95。
- DB schema 1 / unavailable-1，253,952 bytes，0 筆。全量查詢效能 BLOCKED。中階 4 GB 實機、release 冷啟動 p95、暖／冷各 100 筆查詢、Macrobenchmark、長時 ANR 與 Android 17 驗證 NOT RUN。
- Android 16 KB 頁面相容性已做靜態檢查，含 ZIP 對齊與 arm64-v8a、x86_64 ELF LOAD 對齊。實際 16 KB 核心裝置安裝 NOT RUN。
- APK 大小見 build-report.md。目錄補齊後請以新快照再量，驗收步驟見 acceptance.md。

## 附件索引補測

新建 Guide26FirstUpload（API 26 x86，480×800，TCG）。系統首次初始化時 System UI 及 system 先後未回應，選擇等待後恢復，發生在安裝前。確定無預設網路才執行 adb install。第一次啟動 Debug 的 logcat Displayed +9s607ms，單一樣本，並非可輸入時間。索引 1,155,072 bytes、730 組名稱，搜尋與來源核對結果見附件報告及測試報告。正式資料及 4 GB 中階實體機的時延仍未量測。
