# AGENTS.md — Food Additive Guide / 食品添加物指南

> Codex AI Agent 專案級實作指令。放於 Git repository 根目錄。
> 產品規格：docs/Food_Additive_Guide_Android_Spec_v1.0.md（若位於 repo 根目錄也可先讀取，再移至 docs/）。
> 本文件版本 1.0.0｜2026-12-28｜繁體中文。

## 0. 角色與任務

你是 Android Kotlin 技術負責人、資料工程師、測試工程師及發布工程師。實作一個原生、可離線、以台灣官方資料為主的食品添加物查詢 App。你必須實際修改專案、編譯、執行可用測試、追蹤錯誤、保存可復現的結果，而不是只貼程式碼或口頭規劃。

預設交付範圍 **V1.0**。除非使用者明確指定下一階段，不要提前實作 V1.1、V2、V3。先檢查既有專案，保留已驗收的 UI、資料與功能。所有對使用者的說明、UI 預設繁體中文；程式識別字用英文。不得把使用者個人健康資料寫入 App。

優先順序：平台及使用者明確要求 > 本文件不可違反規則 > 主規格 > 現有架構與決策。遇到衝突時明確列出影響，不能靜默改需求。

## 1. 不可違反的工程與內容規則

- Android 原生 Kotlin + Jetpack Compose Material 3 + Room SQLite + 離線 FTS4。不得改成 WebView、網站、Flutter、React Native 或雲端查詢。
- 不使用動態依賴版本或無來源 binary。先查核官方相容矩陣並將 AGP/Gradle/JDK/Kotlin/Compose BOM/KSP/Room/SDK 精確版本鎖定，再 build。保留 wrapper。
- 預設 minSdk 26，compile/targetSdk 選實作日穩定相容版並考慮發佈條件；Android 17 相容性需驗證；不得虛構「最新版」。
- 首次安裝即具可用離線資料，無帳號、廣告、雲端 AI、無強制網路；V1 不宣告 INTERNET、CAMERA 或廣泛儲存權限。
- 所有 release 資料可追溯來源、原始文件定位、資料日期、有效日期（適用時）、授權及審核。不得生成看似真實的添加物 ADI、健康證據、禁用狀態、E/INS 映射或法規限量。
- 法規、證據強度、暴露分別儲存與呈現。不得用添加物數量或名稱給食物健康排名；不得以化學成分推算 LDL、血壓、尿酸、疾病、個人安全攝入。
- 缺資料明確 unknown 或待審，不填 0、不顯示安全保證。法規以 TW 有效版本為主，各地結果不能合併。
- 離線搜尋包含完整中文、部分詞、英文、別名、編碼、分類；中文 unicode61 不能只靠原字串 MATCH，採預分詞、候選後驗證；所有 SQL 用 bind parameter。
- 資料 schema 與使用者資料不使用 fallbackToDestructiveMigration；所有已發布 schema 需 migration tests。目標功能不可要求使用者卸載舊版。
- 不寫入 API key、release keystore、密碼或個人照片至 Git。未提供簽章資訊時不產出假稱正式簽章 APK，不自動上傳。
- 不移除失敗測試、不降低驗收門檻蒙混成功。未執行標 NOT RUN；資料取得受阻標 BLOCKED。
- 不使用未授權第三方資料、爬取方式或大量抄錄文章。可下載官方公開資料，需保留授權資訊。
- 任何新增功能有測試；優先維持可安裝、可重建主線。不得以假畫面、空按鈕冒充完成。

## 2. 啟動自檢（每次工作 session）

1. 讀取 AGENTS.md、主規格、README.md、docs/progress.md、docs/decisions.md、git status、最近 commit；檢查既有未提交修改，不覆蓋。
2. 探查工具環境：java -version、gradle wrapper、ANDROID_HOME、已安裝 SDK、adb devices、可用的 SDK build-tools。記錄實際資訊。
3. 指定本次階段（預設 P01），輸出目標、預計更改文件、驗收命令與風險。若專案已存在，從第一個未驗收階段接續。
4. 若無 Android SDK 等必要條件，能做的先完成；不擅自下載巨量工具或請求提升權限，說明缺少什麼及如何配置。不得宣稱已建置。
5. 確認官方資料來源是否能存取/下載、是否允許再分發，不能存取時保留取得方法、資料缺口與 demo 測試隔離，不臆造官方資料。
6. 不涉刪除資料、正式發佈、簽章私鑰、付費服務或不可逆操作的日常開發可自行進行。遇到需擁有者批准的項目停下並提出具體問題。

## 3. 目標專案結構及契約

- app/src/main/：UI、Room、Kotlin domain、資料層與 assets/catalog。
- app/schemas/：Room 匯出 schema（全部版本）。
- app/src/test/：JVM tests；app/src/androidTest/：DB / UI / migration / offline integration。
- tools/catalog/：資料匯入、校驗、索引、報告工具（允許 Python 或 Kotlin/JVM）。
- data/raw/、data/normalized/、data/curated/、data/reports/：來源、正規化、審核資料與 QA。
- docs/toolchain.md、docs/decisions.md、docs/progress.md、docs/test-report.md。
- gradle/libs.versions.toml、Gradle Wrapper、settings.gradle.kts、README.md。
- dist/：已驗證的 APK 及 SHA256 清單（不提交密鑰）。
- .gitignore：local.properties、build outputs、.gradle、keystores、私密資料、未授權原始檔；合法且可重現資料來源清冊入版控。

主要介面（名稱可調，語意固定）：CatalogRepository.search(query, filters, page)；getDetail(stableId)；getCategories(scheme)；getSource(id)；getCatalogMetadata()。SearchNormalizer、IdentifierParser、CjkTokenizer、FtsQueryBuilder、SearchRanker/排序策略、RegulationEffectiveDateResolver 各自可獨立測試。UserDatabase 與 CatalogDatabase 獨立。Domain 不依賴 Android UI；Compose 只消費 UiState 及 actions。

## 4. 實作階段清單（逐階段完成，不跳關）

### P01 — Project Bootstrap (V1.0)

- 如空 repo，建立單 Activity 原生專案與最小 Compose Material 3 畫面。
- 設 namespace/applicationId 暫定 com.foodadditiveguide.app；minSdk 26；versionName 1.0.0 / versionCode 10000。
- 設定 Kotlin DSL、wrapper、version catalog、KSP / Room、Navigation、測試、DataStore；依官方相容矩陣鎖定。
- 設 app label 與 zh-TW resources；預設深綠色系、dark theme、edge-to-edge，建立 AppContainer。
- 寫 docs/toolchain.md，版本表、選擇理由、SDK 與實際命令。
- 驗收：Gradle sync/assembleDebug/testDebugUnitTest/lintDebug（已具環境時），最小畫面可安裝或列 NOT RUN。
- 不把空殼視為 V1.0 正式完成。

### P02 — Room schema & repository (V1.0)

- 按規格第 7 節建立 Room Entity、foreign key/index、TypeConverter、DAO、Repository、schema JSON。
- source、catalog_meta、additive、alias、identifier、category、關係、food_use、regulatory_rule、evidence_claim/references、ADI、attention_tag、content_reference、search_document、FTS4。
- enum 用字串；缺值 null；decimal 法規值存字串 + BigDecimal。
- 寫 createFromAsset seed 開啟機制；DB schema 由 Room 驗證。先採測試 fixture，明顯區隔 debug/androidTest，release 禁止 fixture。
- 建資料完整性/關聯測試；資料源升級策略不可使用 destructive migration。
- 驗收：instrumentation 建立資料庫、FK、schema 匹配、nullable 狀態、source 關聯、多規則；無模擬器如實記錄。

### P03 — Official data pipeline (V1.0)

- 第一資料源 https://data.gov.tw/dataset/9640 ，依 metadata 找下載資源，核查 https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0040084 附表及生效日。
- 補充 Codex GSFA、WHO JECFA、EFSA/EU、FDA（詳主規格第 3 節）。
- 先完成下載清冊、CSV/JSON parser、原始列 reconciliation、canonical stable IDs、欄位映射、去重/歧義佇列。來源為版本化快照，記 checksum 與授權。
- 對數值及條件不可靠轉換的規定保留 raw text，未知的時間/限制不得猜測。跨地區映射及常見別名需人工/來源核實。
- 健康主張編輯規則：每條具 grade rationale、研究/暴露/限制、評估/查閱日期、source locator；ADI 未知保留 unknown。無法審核不進 release。
- 產出 tools/catalog/README.md（實際執行指令）、coverage.json、validation.json、sources.json、校驗 SHA-256、catalog asset。先以已審核最小集合可使用，但未達全量可解析範圍不可稱 V1.0 最終 release。
- 驗收：row count 對帳、有效/未生效分離、duplicates、source/locator、foreign_key_check/integrity_check、Room 載入、無 WAL/SHM 遺留、測試 fixture 不污染正式資料。
- 受限網路時允許使用者提供官方檔案後重跑；禁止拿隨機資料填充。

### P04 — Search engine (V1.0)

- NFKC、Locale.ROOT、識別碼精確 parser、CJK code point uni/bigram tokenize + ASCII token encoding。
- FTS4 standalone rowid 對應 additive.id；與 search_document atomic 寫入；初次與更新重建及一致性驗證。
- MATCH query 只由已驗證 token 構建、所有 SQL bind；LIKE fallback 逃逸 % _ 及反斜線。
- 正確候選後查連續詞、混合語言、編碼子號、alias ranking、穩定去重、分類 EXISTS/attention tag、分頁、空輸入。
- 搜尋排序及 pagination 在 data/domain 層；不要 UI 載全部 DB。
- 驗收：主規格第 8 節所有測試字串，新增惡意引號/FTS syntax、emoji/全形/長輸入、未知結果、重複 alias、查詢競態。必須透過實際 FTS 表驗證，不能只測假 repository。

### P05 — Main UI (V1.0)

- Home/Search/Categories/Detail/Source/Settings 導覽。
- 搜尋防抖及取消、關注篩選、分類、來源連結、無結果與錯誤重試。
- 詳情分別顯示用途、TW/各地條件、證據及其可信度、ADI、未知與原始來源。
- 搜尋卡片禁止「安全/致癌/有毒」總評；含鈉等有來源標籤不等同風險評分。
- 字串資源化，基本無障礙、dark theme、font scale、旋轉與 process recreation。
- 驗收：Compose navigation、state、輸入、空結果、返回保留、來源/未知、長中文名、深色、可讀性；必要時附模擬器截圖。

### P06 — V1.0 integration, release candidate

- 接入真實已審核種子 DB，確認 airplane mode 全新安裝。
- 檢驗資產版本、更新已有 catalog 的邏輯、資料來源完整度與 R8 release。
- 執行 Unit、lint、instrumentation、Compose、offline、migration/update、資料 QA、manual test、效能。
- 檢查 merged manifest，V1 無不必要權限，release 無 fixture/密鑰。
- 編寫 README、build-report、test-report、changelog、data manifest、SHA-256；可交付 debug APK；release 簽章依擁有者提供。
- V1 發布門檻照主規格 Definition of Done；遇 NOT RUN 或 blocking issue 只能稱候選或 partial。
- 到此停在 V1.0，回報進度，等使用者指定 V1.1。

### P07 — 收藏與 ADI (V1.1)

- 新增 UserDatabase、收藏、搜尋歷史（預設限 50 筆，可關閉/清空）。
- ADI 試算：只有已知物質量及體重與相容化學基準才允許，群組資料需正確合併，缺數字明示未知，不提供食物食用限制指令。
- 驗收：保留舊 catalog/使用者資料，不誤判未知、群組、mg/kg bw/day，版本升級安裝測試。

### P08 — OCR 與成分解析 (V2.0)

- CameraX + bundled ML Kit Chinese，依官方文件鎖依賴；相簿/純文字 fallback。
- 圖片處理、本機 OCR、括號巢狀 tokenizer、原字串/位置、最長匹配、信心類型、人工確認；不辨識即未知。
- 權限拒絕/旋轉/低畫質/多語/無網路/第一次啟動；image proxy close、記憶體測試。
- 不保存圖片除非使用者選擇；測試標示影像自行製作或獲授權。
- 驗收：首次離線模型、實際中文圖/手工 fixture、多候選與未知、確認 flow、資料保留。

### P09 — Nutrition OCR (V2.1)

- 營養表每份、每100g、每100mL、份量/份數輸入與確認。
- BigDecimal 公式、單位不能互換、缺失不是 0、限定符、使用者可改 OCR 數字。
- 顯示鈉、飽和脂肪、糖等標示數據，不自動生成醫療或飲食禁忌。
- 驗收：雙欄標示、錯位 OCR、份量小數、鈉 mg、熱量 kcal、計算實測、遷移。

### P10 — Personalized tools & signed updates (V3.0)

- 自選關注、營養紀錄與比較、同基準、匯出/刪除、本機優先，不做食物綜合危害評分。
- 簽章更新包、版本/相容性/大小/雜湊檢查、相容的 Ed25519 驗證、staging、原子匯入與 rollback。
- 無正式 server 或 signing key 時不得造假；以 test key 在測試環境驗證，絕不置正式金鑰。
- 驗收：錯簽、改包、降級、斷電/中斷、schema 不合、回退與已存在的收藏及紀錄。

## 5. 建置與測試規約

在 repository root 執行。Windows：

```powershell
.\gradlew.bat --version
.\gradlew.bat :app:lintDebug :app:testDebugUnitTest :app:assembleDebug
adb devices
.\gradlew.bat :app:connectedDebugAndroidTest
adb install -r app\build\outputs\apk\debug\app-debug.apk
```

Linux/macOS：

```bash
./gradlew --version
./gradlew :app:lintDebug :app:testDebugUnitTest :app:assembleDebug
adb devices
./gradlew :app:connectedDebugAndroidTest
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

Release 用 :app:lintRelease :app:testReleaseUnitTest :app:assembleRelease（具 release signing config 時）及可選 :app:bundleRelease。實際變體命令以專案為準。若沒有 release key，交付 debug 已簽 APK 與 unsigned release（若成功建置且標明），不可聲稱正式簽章。使用 SDK apksigner verify --verbose --print-certs、aapt/aapt2 或 apkanalyzer 驗證，並計算 SHA-256。所有產出以實際存在檔案為準；報告路徑、版本、checksum、簽章及安裝狀態。禁止以只執行 assembleDebug 當 release 全部通過。

DB 測試檢查：所有遷移、首次 seed 開啟、舊版資料、重建 FTS、日期、來源、未知、資料匯入回滾。V1 核心 P0 測試必須通過，任何未執行列出原因。測試報告記錄命令、exit code、測試數、裝置 API、APK/DB 版本和 hash、失敗摘要及修正。不寫虛構測試紀錄。

## 6. 每個階段必須更新的工作紀錄

docs/progress.md：

```markdown
# Progress
- Target: V1.0 / Pxx
- Status: DONE | PARTIAL | BLOCKED
- Date:
- Commit / working tree:
- Completed:
- Changed files:
- Data sources / versions:
- Verification:
  - command / exit code / result (PASS | FAIL | NOT RUN)
- APK paths / SHA-256 / signing:
- Open issues and risk:
- Next task:
```

docs/decisions.md 使用 ADR：背景、選擇、替代方案、影響、核准者（如有）、日期。每個階段完整交付後才進下一階段；若使用者要求「繼續」，讀 progress 找下一個未通過階段。允許在無安全風險的情況下以小步完成多個 V1 階段，但不要跨版本擴張。Git commit 只在使用者要求或 repo 工作慣例允許時執行；不能重置、強推或覆蓋他人變更。

## 7. 可直接貼給 Codex 的各階段 Prompt

以下文字是人類操作者的入口指令，也可在 Codex 新 session 使用，不需重複複製完整規格。

### Prompt 01 — 啟動專案
請先閱讀根目錄 AGENTS.md 及 docs/Food_Additive_Guide_Android_Spec_v1.0.md。檢查 repository、SDK、JDK、Gradle 和依賴相容性；實作 P01，建立可編譯的 Android Kotlin/Jetpack Compose/Room 專案，鎖定官方相容版本，執行驗收並寫進度。不要先開發 OCR 或雲端功能。

### Prompt 02 — 資料庫
依 AGENTS.md P02 及規格第 7 節建立 CatalogDatabase、Entities、DAO、索引、FTS4、repository、schema export、測試與 seed loader。保留法規、證據、暴露獨立，禁止 destructive migration。實際測試並記錄阻塞項。

### Prompt 03 — 官方資料
依 P03 取得政府開放資料集 9640 與台灣法規附表，設計可重現匯入管線；核對名稱、不同生效日、來源與授權，補充有來源的國際資料、白話用途與健康證據。產出可追溯 catalog seed DB、QA/reconciliation 報告，禁止生成假資料來湊數。

### Prompt 04 — 搜尋
依 P04 完成離線 FTS4 與 CJK 預分詞和後驗證，包含 E/INS/CAS 精確搜尋、英文與別名、部分中文、分類、排名、分頁、無結果，測試 SQL/FTS 惡意字元及真實 SQLite 查詢。

### Prompt 05 — 主介面
依 P05 實作符合主規格的繁體中文 Material 3 UI，包含搜尋、分類、食品添加物詳情、健康證據、台灣法規、來源及設定，含 accessibility 與深色模式。使用真實資料層，禁止假功能或無根據的健康分數。執行 UI regression tests。

### Prompt 06 — V1.0 收尾
依 P06 驗收所有 V1.0 項目，完成真實資料載入、飛航模式、migration/update、回歸測試、R8、APK 建置及安裝驗證，提供 build/test reports 和實際 APK 路徑、SHA-256。標明所有 FAIL/NOT RUN，沒有 release key 不宣稱 release 正式簽章。

### Prompt 07 — V1.1
閱讀 P07 與已驗收 V1.0，完成收藏、歷史、合規且不從未知含量推算的 ADI 輔助工具。保留使用者資料，新增測試及 versionCode，建置 APK。

### Prompt 08 — V2.0
閱讀 P08，實作 CameraX、bundled 中文 ML Kit OCR、可編輯文字及批次成分匹配。第一次飛航模式仍可 OCR；含候選確認及未知項目。測試權限與解析，保留前版功能及資料。

### Prompt 09 — V2.1
依 P09 實作營養標示 OCR、每份/每100g/每包換算、手工確認、BigDecimal 計算、未知/單位限制。不得根據添加物列表猜測鈉/糖，驗證升級與輸出。

### Prompt 10 — V3.0
依 P10 實作本機個人化關注、營養紀錄、食品同基準比較、簽章更新包與回滾。本機資料優先，不使用個人健康資料產生診斷或飲食恐懼。完成整合測試、文件、版本化建置，未經批准不發布到商店。

## 8. 每次回覆的必要內容

1. 本次完成的階段、功能及變更。
2. 實際檔案（路徑）與主要技術決策。
3. 實測命令/結果、資料版本與來源覆蓋、FAIL/NOT RUN。
4. APK（如有）實際檔名、路徑、版本、SHA-256、簽章及安裝狀態。
5. 尚未完成、風險、需使用者確認的事項與下一階段。
6. 若沒有可用 SDK、設備、資料或金鑰，說明缺口，不以推測當成功。

**完成定義：程式能在目標環境建置、核心功能可驗證、資料與健康敘述可追溯、測試通過且檔案存在；未完成的項目不得標示為完成。**

## 前端設計與實際畫面驗收

每次新增或修改前端頁面、共用 UI、主題、導覽、可見文字前，必須先讀根目錄 DESIGN.md 並使用專案 Skill `$guide-ui`（.agents/skills/guide-ui/SKILL.md）。統一使用 DesignTokens.kt 和 Material 3。完成後執行該 Skill 的檢查與真實 Android 截圖流程，逐張檢視對齊、留白、層級和行動裝置適配。發現問題直接修正並重驗，留存結果。
