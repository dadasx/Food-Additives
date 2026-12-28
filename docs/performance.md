# 效能與相容性

- 主機為 Debian 13、4 CPU 配額、32 GiB RAM，無 KVM，API 26 x86 模擬器為 TCG 軟體執行。這個環境可檢查最低版本相容性，無法代表使用者實機速度。
- 初次 debug 安裝離線啟動，am start -W 在 12,246 ms 回報 timeout。logcat 隨後記錄 Displayed +38s700ms。樣本 1，僅反映該次虛擬機顯示，未量到可輸入時刻。未以此換算 p95。
- DB schema 1 / unavailable-1，253,952 bytes，0 筆。全量查詢效能 BLOCKED。中階 4 GB 實機、release 冷啟動 p95、暖／冷各 100 筆查詢、Macrobenchmark、長時 ANR 與 Android 17 驗證 NOT RUN。
- Android 16 KB 頁面相容性已做靜態檢查，含 ZIP 對齊與 arm64-v8a、x86_64 ELF LOAD 對齊。實際 16 KB 核心裝置安裝 NOT RUN。
- APK 大小見 build-report.md。目錄補齊後請以新快照再量，驗收步驟見 acceptance.md。

## 附件索引補測

新建 Guide26FirstUpload（API 26 x86，480×800，TCG）。系統首次初始化時 System UI 及 system 先後未回應，選擇等待後恢復，發生在安裝前。確定無預設網路才執行 adb install。第一次啟動 Debug 的 logcat Displayed +9s607ms，單一樣本，並非可輸入時間。索引 1,155,072 bytes、730 組名稱，搜尋與來源核對結果見附件報告及測試報告。正式資料及 4 GB 中階實體機的時延仍未量測。
