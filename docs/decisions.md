# 架構決策

## ADR 01　2026-12-28　原生、離線與可驗證建置
起點為 262b1a8，僅有 README 及 LICENSE。依提供文件建立單 app module，暫用 com.foodadditiveguide.app。使用 Compose、Room KSP、DataStore 及手動注入，避免額外服務與帳號。以 JDK 17 固定工具鏈，原 Java 21 JRE 無編譯器。採 Android debug 簽章供驗收，正式身分由擁有者決定。沒有硬體加速及連線裝置，補充 JVM / Robolectric 測試，裝置項目分別揭露。

## ADR 02　2026-12-28　資料與更新
由 Room 匯出 v1 的 17 表定義，作為建立預載庫的唯一 schema。省略預填 room_master_table，強制首次開啟驗結構。enum 由 Room 以名稱轉換，十進位用文字。後續內容由已驗證 APK 內的完整快照在單一 transaction 重填 catalog，重建 FTS 並驗證，再提交。這保留開啟中的主檔及獨立使用者儲存。禁止破壞性 migration。無已發布舊 schema，V1.1 再建 UserDatabase。

## ADR 03　2026-12-28　來源拒絕連線時保留空結構
官方下載被代理拒絕。審核與欄位版本不明時拒絕入庫。空結構只供程式驗證，App 明示無已審核資料。規格範例只供輸入字串測試，不當作映射、限量或證據。實際發布仍需來源和授權核對。

## ADR 04　2026-12-28　搜尋
輸入依 NFKC、Locale.ROOT、code point 正規化。ASCII 編碼 unigram/bigram 與英文詞分開索引。FTS 僅接收驗證過的 token。以逐段 instr 檢查連續性，英文中段使用參數化 LIKE。以 EXISTS 篩選且限制每頁 40 筆。排名由 SQL 決定。純數字不比 TW。API 26 不依賴 SQLite window functions。

## ADR 05　2026-12-28　狀態與來源
單 Activity、Navigation Compose、SavedStateHandle、DataStore。查詢延遲 200 ms 並取消前次工作，檢查序號才回寫。來源頁顯示本機 metadata 並限制外開 HTTPS 網域。空目錄顯示資料缺口與離線教育說明。應用程式未取得網路、相機或儲存權限。

## ADR 06　2026-12-28　裝置與交付
無 KVM 時使用 Google 官方 API 26 x86 系統映像與 emulator 提供的 TCG 軟體模式。在全新專用 AVD 上關閉網路，adb 安裝並直接呼叫 AndroidJUnitRunner，避免先卸載而破壞升級檢查。APK 與測試 runner 的結束狀態分開判讀。未核實目錄不得以「工程可編譯」取代發布驗收。僅提供 SDK debug 簽章與未正式簽署的 R8 產物。SHA-256 驗證檔由 Gradle 對本次官方 Maven 依賴生成，後續以標準驗證模式重建。

## ADR 07　2026-12-28　隔離附件索引及官方連線

使用者提供 CSV 及部分附表，並允許連網。主機無法證實文件授權、有效版本或所有規格檔。先把附件中可定位的中英文品名及分類放在 Debug 專用索引，資料狀態保留 needs_review。以原始列摘要保留多分類，不把同名當作化學身分。Release 的 SQL 僅允許 reviewed，且 Seed 拒絕預覽庫。匯入工具遇阻擋時保留上一份 main 資產。測試索引不含條件全文、健康主張、識別碼或 ADI。

線上查證由使用者明確點按官方網站或規格檔，交給系統瀏覽器。App 本身保持無 INTERNET 權限，沒有自動上傳、同步或網路查詢記錄。透過外部瀏覽器時官方站點可看見選定的網址。未知網址、同欄多個 PDF 或名稱不符保留待查。網路狀態不影響名稱索引。
