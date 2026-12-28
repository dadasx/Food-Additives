# Food Additive Guide｜食品添加物指南 — Android 完整開發規格書

- 文件版本：1.0.0
- 規劃日期：2026-12-28（Asia/Taipei）
- 產品版本範圍：V1.0–V3.0
- 主要市場：台灣；語言：繁體中文（zh-TW）
- 配套文件：[AGENTS.md](AGENTS.md)
- 文件狀態：可交付實作的基準規格；尚未建立 Android 專案、匯入資料或產出 APK。
- 規格內的效能、資料涵蓋率、版本功能均是驗收目標，不是已完成的測試結果。

## 目錄

1. 產品定位與需求
2. 版本路線與功能驗收
3. 官方資料來源
4. 資料治理與匯入流程
5. 健康風險與證據分級
6. Android 技術架構
7. 資料庫 Schema
8. 離線全文搜尋
9. UI/UX 規格
10. OCR、計算與個人化
11. 安全、隱私與更新
12. 測試與效能
13. APK 建置與發布
14. 交付與 Definition of Done

---

## 1. 產品定位與需求

### 1.1 核心問題

逛超商、超市時閱讀成分標示，看到如「脂肪酸蔗糖酯、玉米糖膠、磷酸鹽、L-麩酸鈉」等名詞，需要快速查明它是什麼、為何加入、常見用途、是否涉及鈉或其他需留意的成分、各地使用規範、已知的健康證據與不確定性。

### 1.2 產品宗旨

- 一個離線、可搜尋、可引用資料來源的食品添加物百科。
- 支援台灣法定名稱、別稱、英文名、INS、E-number、CAS（如適用）。
- 不用登入、無廣告、無訂閱、無強制連網；V1 不需要雲端 AI。
- 讓一般使用者讀懂，而非給食物打分、判定疾病或取代專業醫療。
- 台灣市場的法規預設為 TW；國際資料分開展示。
- 使用者無須知道完整正式名稱即可找到候選項目。

### 1.3 使用者故事

| ID | 使用者故事 | 主要成功條件 |
|---|---|---|
| US-01 | 我想查「玉米糖膠」或「黃原膠」 | 正確別名合併至同一已核實物質 |
| US-02 | 我看到 E250、INS 471 | 依編碼精確查詢，保留子編號差別 |
| US-03 | 我想了解調味劑、防腐劑等 | 可按分類瀏覽並顯示實際作用 |
| US-04 | 我在控制鈉 | 找到含鈉類提示，但不把添加物名稱直接換算為鈉量 |
| US-05 | 我想確認爭議的可信度 | 顯示證據類別、適用劑量、限制和原始來源 |
| US-06 | 我在沒有網路的商店 | 全新安裝後飛航模式仍可使用核心功能 |
| US-07 | 我想把成分表一次找出 | V2 支援本機 OCR、手動貼上、確認後批次比對 |
| US-08 | 我想比較食品 | V3 根據有數字的營養標示做同基準比較，不做毒性排序 |

### 1.4 不在範圍內

診斷、處方藥建議、醫療風險預測、個人減重處方、從成分順序推算添加物實際用量、用添加物數量判定食品風險、保證無過敏、聲稱審核資料等同官方核可 App。V1 不做條碼商品庫，也不宣稱網路上所有食品都已收錄。

## 2. 開發路線與功能驗收

| 版本（versionCode 預案） | 內容 | 發布門檻 |
|---|---|---|
| V1.0.0 (10000) | 開放資料匯入、離線百科、FTS4、別名/編碼搜尋、分類、詳情、來源、設定、深色模式 | TW 有效資料來源可追溯；飛航模式成功；搜尋及資料完整性測試通過 |
| V1.1.0 (10100) | 收藏、歷史、刪除紀錄、ADI 獨立說明及有條件的試算 | 使用者資料持久化、升級保留；無用量不估算 |
| V2.0.0 (20000) | CameraX、相簿匯入、離線中文 OCR、可編輯文字、批次成分解析 | 首次離線 OCR 通過；不確定項目需確認；拒絕相機權限仍可貼上文字 |
| V2.1.0 (20100) | 營養標示 OCR、份量換算、鈉/糖/飽和脂肪等 | 單位/份量校驗；數字經使用者確認；結果可手算復核 |
| V3.0.0 (30000) | 自訂關注項目、營養紀錄、同基準比較、資料更新包、匯出/刪除 | 更新包簽章、回滾及使用者資料保存；所有核心功能仍離線 |

版本碼後續補丁遞增且不可重用已發行版本碼。應用程式版本、Room schema version、catalog content version 三者分開。V1.0 先交付，不因遠期功能拖延核心功能。

### 2.1 V1.0 優先級

- P0：首次離線啟動、完整資料來源/版本、查詢、分類、詳情、來源入口、TW 法規有效日期、證據不足提示、測試、可安裝 debug APK。
- P1：深色、無結果提示、結果排序、無障礙、清楚的含鈉/過敏注意欄位、release 建置。
- P2：僅在 P0/P1 驗收後調整動畫、微交互；V1.1 才新增收藏和歷史持久化。

資料目標：覆蓋取得之官方資料快照內所有可解析、在範圍內的 TW 品項與條件；原始列數、去重數、有效/未生效數、未解析數、條件列數必須可核對。不把資料列數當成物質數。不要求固定筆數以免捏造補齊；常見物質至少逐項查證 50 筆白話用途與證據（達不到時列缺口，不標示已完成）。

## 3. 官方資料來源

以下入口於文件編寫日期查詢並核對；不等同已下載全部資料。實作時再次確認有效日期、使用條款及取得方式。資料包中存實際文件/條文/評估網址，不只網站首頁。

| ID | 官方機構 / 網址 | 用途與限制 |
|---|---|---|
| TW-LAW | [全國法規資料庫：食品添加物使用範圍及限量暨規格標準](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0040084) | 台灣法規權威；附表一使用範圍/限量、附表二規格等；逐項查有效日期，已公告未施行條文不得當現行規定 |
| TW-OD | [政府資料開放平臺資料集 9640](https://data.gov.tw/dataset/9640) | TFDA 准用資料機讀來源，頁面列 CSV/JSON/XML；依資源 metadata 取得實際下載 URL，不虛構 API |
| CX-GSFA | [Codex GSFA Online](https://codex.fao.org/codex-texts/codex-online-databases/gsfa) | INS、功能類別、食品分類與使用規定；國際標準不等於台灣法規 |
| JECFA | [WHO JECFA 評估資料庫](https://apps.who.int/food-additives-contaminants-jecfa-database/Home) | ADI、評估歷史、CAS、報告及規格連結；每項讀原評估及後續修訂 |
| FAO-SPEC | [FAO JECFA 規格查詢說明](https://www.fao.org/food/food-safety-quality/scientific-advice/jecfa/jecfa-additives/online-help/en/) | 核對物質身分、功能用途及規格 |
| EU-REG | [歐盟食品添加物資料庫](https://food.ec.europa.eu/food-safety/food-improvement-agents/additives/database_en)、[EU Rules](https://food.ec.europa.eu/food-safety/food-improvement-agents/additives/eu-rules_en) | EU 法規 1333/2008 及相關附表、E 編碼、條件；應追至實際法律文本及生效日 |
| EFSA | [食品添加物評估與再評估](https://www.efsa.europa.eu/en/topics/topic/food-additives) | 科學評估、ADI、資料缺口、暴露；引用個別 opinion 的 DOI/URL，而非僅入口 |
| US-FDA | [FDA Substances Added to Food](https://www.fda.gov/food/food-additives-petitions/substances-added-food-formerly-eafus) | 美國部分物質及法規索引；列入資料庫不代表均由 FDA 核可，需再核 21 CFR 與用法 |
| WHO-EDU | [WHO 食品添加物 fact sheet](https://www.who.int/news-room/fact-sheets/detail/food-additives) | 食品添加物、ADI、風險評估概念教育 |

TW-OD 常見欄位：類別、中文品名、英文品名、使用食品範圍及限量、使用限制、規格、類別說明。不得假設列格式永久不變；遇到變更 fail closed。TW-LAW 頁存在部分條文未生效的情況，必須保留該差異。TW 法規衝突時，確認法規版本與條文效力，不以政府開放資料的下載日期取代生效日期。EU E-number 與 INS 是不同的編碼體系，可能一致但不得機械互換。允許同一編碼指向群組或不同規格候選。

### 3.1 來源層級

- 法規：各司法管轄區的有效法律及主管機關公告。
- 健康證據：JECFA、EFSA 等評估原文；其次為適切的系統性回顧、原始研究，需經內容審核。
- 技術用途與別名：官方規格、命名紀錄或具權威的技術來源。
- 部落格、自媒體、未審核生成式內容不可當證據。
- 不假設官方網站所有內容皆可全文轉載。核實資料授權、署名、再分發；研究文章只作自行撰寫摘要加連結。無法確認時不封裝全文。

## 4. 資料治理與匯入流程

### 4.1 資料管線（開發端，不在 App 內爬站）

```mermaid
flowchart LR
  A[官方資料與法規快照] --> B[來源清冊與 SHA-256]
  B --> C[欄位與格式解析]
  C --> D[名稱/識別碼映射與去重]
  D --> E[逐條來源及內容審核]
  E --> F[結構化資料與錯誤報告]
  F --> G[Room 相容種子 DB]
  G --> H[完整性與搜尋驗證]
  H --> I[App assets 與版本資訊]
```

目錄：data/raw/（下載快照，遵守授權）、data/normalized/、data/curated/、data/reports/、tools/catalog/、app/src/main/assets/catalog/。開發工具可用 Python 3 或 Kotlin/JVM；App 本身全部 Kotlin。

1. 下載檔案後記錄原 URL、下載時間、來源版次、授權、SHA-256、ETag（若有）；原始資料唯讀、不得覆寫既有快照。
2. UTF-8/UTF-8 BOM/明示來源字符集處理。CSV 用標準 parser，禁止 split(',')；HTML/PDF 不保證結構完整，需人工確認。
3. 為實體分配不隨名稱改動的 UUID stable_id 與單調整數 id；在 data/curated/id-map.json 固定映射，拆分合併要歷史 mapping。禁止用資料列號當永久實體識別碼。
4. 每個原始列保留 source_record_key、原始條件文字、頁/節定位；同物質多用途及多條件均保留。
5. 名稱近似、E/INS 值相似不自動合併；異構物、鹽類、水合物、群組區分。
6. 原始用量文字不能可靠轉換時保留 raw_text，數值留 null，不臆測。
7. reviewed/needs_review/rejected 三態，正式資料只公開 reviewed；測試資料只能在 debug test fixtures，禁止出現在 release。
8. 產出 validation.json、coverage.json、sources.json、changelog.md；source row reconciliation 應能對帳（每列匯入、排除含理由或待審）。
9. 使用由 Room 匯出 schema 所建立並測試相容的 SQLite 資料庫；封裝前 WAL checkpoint、關閉所有連線、確認無 WAL/SHM 殘留，PRAGMA integrity_check、foreign_key_check、FTS 索引重建與一致性驗證。

### 4.2 最小白話內容

每筆詳情：名稱、別名、用途與機制（可中性說明）、典型食品例子（不能推定某商品含有）、法規條件、健康評估與注意、ADI（有來源才提供）、來源日期與版本、未核實欄位明確顯示。優先檢查常見名稱：L-麩酸鈉/味精、亞硝酸鈉、鹿角菜膠/卡拉膠、磷酸鹽、脂肪酸甘油酯、異抗壞血酸鈉、脂肪酸蔗糖酯、玉米糖膠、修飾澱粉（含 INS 1422/1442 等）。這是查證清單，不代表其所有編碼、准用狀態或安全敘述已核實。麥芽糊精、食鹽等一般成分可於 V2 加入非添加物字典，標示「一般成分」，不可強行分類為食品添加物。

## 5. 健康風險與證據分級規則

### 5.1 三條獨立軸（不得合成毒性分數）

| 軸 | 值 | 顯示規則 |
|---|---|---|
| 法規狀態 | permitted_with_conditions / prohibited / not_listed / unknown / not_yet_effective / historical | 必須連同地區、食品類別、有效日期、條件；not_listed 不直接等於違法 |
| 健康證據可信程度 | A / B / C / D / U | 每則健康主張單獨評估，不是物質永久屬性 |
| 暴露情境 | known / estimated / unknown | 無含量時是 unknown，不產生個人風險預測 |

### 5.2 證據分類（本 App 編輯框架，非官方 GRADE 分級）

| 代碼 | 中文 | 判準 |
|---|---|---|
| A | 較高可信 | 現行且與主張直接相關的權威完整評估，或具有一致性、直接性與方法品質的整體人類證據；需記錄適用範圍及侷限 |
| B | 中等可信 | 有相應人類研究或綜合評估，但有一定不確定性，例如效應估計不精確或適用性限制 |
| C | 有限證據 | 觀察性關聯、小樣本、結果不一致等；只能說關聯或待確認 |
| D | 初步/間接 | 主要動物、體外或機制推測；不得外推為一般飲食劑量已證實危害 |
| U | 尚無足夠資料 | 查無可用評估、資料不適用或資訊不足，不能解讀成安全或不安全 |

分類按主張、研究人群、暴露量、途徑、時間、結局與方法品質，記錄 bias、directness、consistency、precision 等理由。不能因機構名稱或單篇論文自動給 A。若評估彼此有差異，並列日期、範圍、基準與分歧原因。每則主張有 reviewer、reviewed_at、source、evidence rationale、限制、是否仍有效。

### 5.3 風險敘述

- 危害是可能造成的作用；風險須考慮暴露與情境。用量、頻率、族群不可省略。
- 合規使用不等於對每個人零風險；有危害研究不等於日常吃到就發生。
- 不使用「毒、致癌添加物清單、紅燈禁吃、天然零風險」等無脈絡結論。
- 不能以高劑量動物研究直接推論食品用量。若涉及致癌危害分類，明確區分危害分類和風險，不用 IARC 類別計算個人機率。
- 含鈉、含磷、可能有特定敏感族群注意事項屬獨立標籤，需有來源且不是一律禁食。不能從含鈉添加物的存在反推整份食品鈉量，應使用食品營養標示的總鈉。
- 添加物與 LDL、尿酸、血壓、血糖的關聯，只能在有適切證據時就具體暴露及結局說明，不以化學名稱判定升高。
- UI 常駐短句：「添加物的風險與用量及情境有關；本資料為教育用途。」
- 未知品名、過敏資訊、食品分類均不得呈現為安全保證。

### 5.4 ADI 資料

ADI 為長期每日攝入的健康指引值，不是單次急性中毒界線或鼓勵攝取的目標。必存評估機構、日期、mg/kg bw/day、區間/上限、化學計算基準（例如以某基團計）、適用物質或群組、原文及來源。類別：numeric、not_specified、not_allocated、withdrawn、not_applicable、unknown；「ADI 不需訂定」不是 0，也不是無限制。不同評估機構不可直接合併；群組 ADI 要以相同化學基準計算各成員合計。V1.0 僅顯示有核實來源的評估，V1.1 試算必須由使用者輸入已知或明確估計的實際添加物量及體重，並標示估算/單位與缺少其他來源暴露。缺任一資訊禁止顯示比例；不可用法規限量假冒商品含量。

## 6. 技術架構

| 元件 | 規格 |
|---|---|
| 平台 | 原生 Android；minSdk 26 (Android 8.0，設計預案)，實作時依依賴驗證 |
| compileSdk/targetSdk | 實作時選已發布且工具鏈相容的穩定 SDK，target 應符合發布通路要求；在 Android 17 實機測試；不假設 preview 已穩定 |
| 語言 | Kotlin，Gradle Kotlin DSL |
| UI | Jetpack Compose Material 3、Navigation Compose、ViewModel、SavedStateHandle、StateFlow |
| 架構 | 單 Activity、MVVM + repository + domain use case；UDF；Compose 不直接存取 DAO |
| DB | AndroidX Room / SQLite，FTS4 unicode61，自訂中文切詞索引；KSP；Room schema export |
| DI | V1 manual AppContainer + ViewModel factory；如新增 Hilt 需記錄理由 |
| 設定 | Preferences DataStore |
| 非同步 | Kotlin Coroutines + Flow，IO 用 Dispatchers.IO 或 Room suspend，查詢取消與防抖 |
| 測試 | JUnit、kotlinx-coroutines-test、Room testing、AndroidX Test、Compose UI test |
| OCR（V2） | CameraX、ML Kit bundled 中文模型；來源與相容性驗證後鎖定版本 |
| 打包 | Android Gradle Plugin、Gradle Wrapper、R8、APK；可選 AAB |
| 網路 | V1 無 INTERNET 權限；外部官方來源 via ACTION_VIEW 由使用者啟動瀏覽器 |

不得使用動態版本（+、latest.release）、SNAPSHOT 或為了快速編譯切換至不相容/不明 fork。以官方 AGP、Gradle、JDK、Kotlin/Compose Compiler、KSP、Room、Compose BOM 相容矩陣為準。第一階段將實際選擇及測試結果寫入 docs/toolchain.md 及 gradle/libs.versions.toml。JDK 優先官方 AGP 支援之 JDK 17 或 21；以選用矩陣決定，不能混用。保留 Gradle Wrapper (distributionSha256Sum)、依賴版本鎖定及校驗。建置時可選 Android Studio 相容穩定版本。

### 6.1 專案結構（先單 app module，複雜後再拆）

```text
FoodAdditiveGuide/
├── AGENTS.md
├── README.md
├── docs/
│   ├── Food_Additive_Guide_Android_Spec_v1.0.md
│   ├── toolchain.md
│   ├── decisions.md
│   └── progress.md
├── gradle/libs.versions.toml
├── gradle/wrapper/
├── gradlew / gradlew.bat
├── settings.gradle.kts
├── build.gradle.kts
├── data/{raw,normalized,curated,reports}/
├── tools/catalog/
└── app/
    ├── build.gradle.kts
    ├── schemas/
    └── src/
        ├── main/
        │   ├── AndroidManifest.xml
        │   ├── assets/catalog/
        │   ├── res/values[-zh-rTW]/
        │   └── java/com/foodadditiveguide/app/
        │       ├── di/
        │       ├── data/{catalog,user,repository,preferences}/
        │       ├── domain/{model,search,usecase}/
        │       ├── ui/{navigation,theme,home,search,detail,categories,settings}/
        │       └── MainActivity.kt
        ├── test/
        └── androidTest/
```

namespace/applicationId 暫定 com.foodadditiveguide.app，發布前由擁有者確認唯一性；定案後不得更動以免無法更新。預設 app label「食品添加物指南」。繁中預設 strings.xml，英文名稱保留官方原文；不將 UI 字串寫死於 Composable。

### 6.2 資料流

UI -> ViewModel intent -> use case -> repository -> Room DAO -> Flow/結果 -> immutable UiState -> UI。使用 collectAsStateWithLifecycle；狀態至少 Initial/Loading/Content/Empty/Error。導覽傳 stable_id 字串，不傳整個物件。來源頁瀏覽器不可用時可複製 URL。

## 7. 資料庫 Schema

### 7.1 邏輯設計

一個 Room CatalogDatabase 儲存百科（包括索引），另一個 UserDatabase 儲存收藏、歷史及後續營養紀錄。V1.0 user DB 可不建，V1.1 再引入。用 stable_id 連動，不建立跨 DB FK。內容更新不能刪除使用者資料；某 stable_id 已退役則收藏顯示歷史名稱與「資料已更新」。Room 以 Entity 宣告為唯一物理 schema，以下欄位契約必須落實；SQL 片段為設計示範，生成 DB 必須與 Room export 一致。

欄位型別：I=INTEGER/Long（布林 0/1），T=TEXT，R=REAL（需精確的十進位用 T + BigDecimal，數值欄位不用浮點比較法規），?=NULL，PK=主鍵，FK=外鍵，UQ=唯一。未標 ? 為 NOT NULL。所有 text 日期用 ISO 8601 YYYY-MM-DD；時間戳用 UTC epoch milliseconds。字串 enum 採 converter 與 importer validator；不得依 enum ordinal 存 DB。

### 7.2 CatalogDatabase v1

| Table | 欄位與約束 |
|---|---|
| catalog_meta | key T PK, value T；至少 content_version, generated_at, schema_version, source_cutoff, search_index_version |
| source | id I PK, authority T, jurisdiction T, title T, url T, document_version T?, published_date T?, retrieved_at I, license_note T?, sha256 T?, language T, document_kind T, status T |
| additive | id I PK, stable_id T UQ, name_zh T, name_en T?, normalized_name T, kind T (additive/group/ingredient/processing_aid/unknown), summary_zh T?, function_explanation_zh T?, review_status T, is_active I, reviewed_at I?, primary_source_id I FK source |
| additive_alias | id I PK, additive_id I FK additive, alias T, normalized_alias T, language T, kind T, source_id I FK source; UQ(additive_id,normalized_alias,kind) |
| additive_identifier | id I PK, additive_id I FK additive, scheme T (INS/E/CAS/TW/JECFA/OTHER), value T, normalized_value T, source_id I FK source; UQ(additive_id,scheme,normalized_value) |
| category | id I PK, scheme T (TW/CODEX/APP), code T, name_zh T, name_en T?, source_id I? FK source; UQ(scheme,code) |
| additive_category | additive_id I FK additive, category_id I FK category, source_id I FK source; composite PK(additive_id,category_id) |
| additive_relationship | id I PK, from_id I FK additive, to_id I FK additive, relation T (member_of/related/replaced_by), source_id I FK source; UQ(from_id,to_id,relation) |
| food_use | id I PK, additive_id I FK additive, food_example_zh T, explanation_zh T?, source_id I FK source, locator T? |
| regulatory_rule | id I PK, additive_id I FK additive, jurisdiction T, status T, food_category_code T?, food_category_text T, limit_type T, max_value_decimal T?, unit T?, basis T?, qualifier T?, raw_text T, restrictions T?, effective_from T?, effective_to T?, published_date T?, source_id I FK source, source_record_key T, locator T, reviewed_at I; UQ(source_id,source_record_key) |
| evidence_claim | id I PK, additive_id I FK additive, topic T, claim_zh T, evidence_grade T, reason_zh T, study_type T, population T?, exposure T?, outcome T?, direction T?, limitations T, reviewer T, reviewed_at I, review_status T, supersedes_id I? FK evidence_claim |
| evidence_reference | claim_id I FK evidence_claim, source_id I FK source, locator T, relevance T; composite PK(claim_id,source_id,locator) |
| adi_assessment | id I PK, additive_id I FK additive, authority T, status T, low_decimal T?, high_decimal T?, unit T?, chemical_basis T?, group_additive_id I? FK additive, population T?, assessment_date T?, raw_text T, interpretation_zh T, source_id I FK source, locator T, supersedes_id I? FK adi_assessment |
| attention_tag | id I PK, additive_id I FK additive, tag T (contains_sodium/contains_phosphorus/sensitivity/other), note_zh T, source_id I FK source, locator T, review_status T |
| content_reference | id I PK, additive_id I FK additive, field_key T, source_id I FK source, locator T; UQ(additive_id,field_key,source_id,locator) |
| search_document | additive_id I PK FK additive, name_norm T, aliases_norm T, identifiers_norm T, body_norm T, index_terms T |
| additive_fts | virtual FTS4, rowid I PK (= search_document.additive_id), index_terms T |

limit_type enum：numeric/gmp/quantum_satis/prohibited/not_stated/other；法規數值欄位與原文字段共存；不能以 0 代替未知。不確定生效日期的規則不可渲染成已有效；依法規條文補足後才能公開。群組上限、食品分類排除、以特定化學物質計、殘留量與最大使用量應保留原文條件。

索引：所有 FK 子欄位；additive(normalized_name), alias(normalized_alias), identifier(scheme,normalized_value), category(scheme,code), rule(additive_id,jurisdiction,effective_from), evidence_claim(additive_id,review_status), adi_assessment(additive_id,authority,assessment_date), food_use(additive_id), attention_tag(tag,additive_id)。關聯表複合主鍵若無法覆蓋反向查詢應加索引。Catalog 採 RESTRICT/NO ACTION 或明示 CASCADE（僅 subordinate rows），不可任由來源或實體被誤刪。

### 7.3 關鍵 Room 片段（需編譯驗證）

```kotlin
@Fts4(tokenizer = FtsOptions.TOKENIZER_UNICODE61)
@Entity(tableName = "additive_fts")
data class AdditiveFtsEntity(
    @PrimaryKey @ColumnInfo(name = "rowid") val rowId: Long,
    @ColumnInfo(name = "index_terms") val indexTerms: String
)

@Dao
interface FtsDao {
    @Query("SELECT rowid FROM additive_fts WHERE additive_fts MATCH :query")
    suspend fun findIds(query: String): List<Long>
}
```

此為 standalone FTS table（不使用 contentEntity/外部內容觸發器）；每次建資料或更新時在同一 transaction 內寫入 search_document 與 FTS，刪除、重建全索引都須測試。上例回傳 id 是最小接口；正式 query 使用 join、分頁與確定排序，禁止把全 DB 拉到 UI。FTS rowid 與 additive.id 一致。一個物質一列聚合搜尋資料，不因多個別名重複結果。使用 @Database(exportSchema = true)；所有 Room schema JSON 入版控。

### 7.4 UserDatabase 後續 schema

| 版本 | Table / 欄位 |
|---|---|
| 1.1 | favorite(stable_id T PK, name_snapshot T, created_at I), search_history(id I PK, query T, normalized_query T, last_used_at I, use_count I) |
| 2.0 | scan_session(id T PK, created_at I, edited_text T, image_uri T?, status T), scan_match(id I PK, session_id T FK, ordinal I, raw_text T, matched_stable_id T?, confidence_kind T, confirmed I) |
| 2.1 | nutrition_label(id T PK, session_id T?, product_name T?, basis T, serving_amount T?, serving_unit T?, servings_per_pack T?, created_at I), nutrient_value(label_id T FK, nutrient_code T, amount_decimal T?, qualifier T?, unit T, confirmed I, PK(label_id,nutrient_code)) |
| 3.0 | user_watch(tag T PK, enabled I), food_log(id T PK, label_id T?, eaten_amount_decimal T?, eaten_unit T?, local_date T, tz_id T, created_at I), food_log_nutrient(log_id T FK, nutrient_code T, amount_decimal T?, unit T, PK(log_id,nutrient_code)) |

營養表保留 snapshot；food_log 不因商品標示之後修改而改寫歷史。session image 預設不存；有 opt-in 才存 app-private file，刪除 session 即連帶刪除。使用者資料表每次 migration 應驗證舊紀錄存續。歷史預設最多 50 筆，可關閉與清空；不保存輸入健康相關敏感文字至分析平台。

## 8. 離線全文搜尋

### 8.1 比對設計

1. 檢索正規化：Unicode NFKC、Locale.ROOT 小寫、trim、合併空白、統一常見全形標點；保留原文字串。中文繁簡差異優先使用人工核實別名，不無條件簡繁轉換化學名。
2. 編碼專用 parser：E 250、Ｅ２５０ 解析為 (E,250)；INS 250 為 (INS,250)。保留 160a(i)、472e 等尾碼；純 250 查編碼候選，不等同全文數字。CAS 以規範格式核對，不能把數字任意連接。TW 編號只在 TW 指定範圍匹配。
3. 中文 FTS4 unicode61 **不能直接保證中文字串中段搜尋**。對連續 Han codepoint 輸出 unigram 與相鄰 bigram；以 ASCII 前綴和十六進位碼編成獨立 token（例：u7389、b73897c73）。使用 code point，非 UTF-16 char。英文使用正規化詞元，保留前綴搜尋。
4. 查詢 bigram AND（單字用 unigram），FTS 候選再對 name/alias/body 的正規化欄位做實際連續子字串確認；混合詞依空白分段，每段須命中適合欄位，避免 bigram 偶然交集。對英文任意中段使用有界的 LIKE fallback（針對名稱/別名/正文，依性能檢驗）。
5. 數字、標點、MATCH 運算符皆不能直接注入原始使用者字串。MATCH 僅由允許的字元 token 建構，所有輸入使用 Room bind parameter；LIKE 逃逸反斜線、% 與 _（ESCAPE '\\'，實際 SQL 為單一反斜線逸出字元）。對空查詢瀏覽全部，不執行空 MATCH；最多 128 code points、20 tokens，超過顯示提示。Punctuation-only query 回傳無結果或提示。
6. 依穩定序：精確識別碼 > 正式名稱完全符合 > 別名完全符合 > 名稱/別名前綴 > 名稱/別名中段 > 功能/說明 FTS 命中。資料來源、名稱排序與 additive.id 作 tie breaker，分頁前排序與去重；不按危險度排序。搜尋類別及含鈉標籤篩選使用 EXISTS 避免 join duplication。
7. 以 debounce 200 ms、mapLatest/flatMapLatest 取消舊查詢；如查詢較慢，以 generation id 避免舊回傳覆蓋新結果。每頁 30–50 筆，可用 Paging 或 keyset；V1 至少限制上限與「更多」分頁。
8. 無結果：提示正式名稱、別名、編碼或縮短關鍵字；可複製輸入供人工查證，不推薦看似安全的替代物。

### 8.2 測試字串（實際期待資料依已審核來源）

| Input | Expected |
|---|---|
| 玉米糖膠 / 黃原膠 | 若來源確認為同物，單一 stable_id |
| 磷酸 | 多項候選且詞段一致 |
| E250 / E 250 / Ｅ２５０ | 同一 E 編碼結果集 |
| INS 471 | INS 精確候選優先 |
| E160a(i) | 不把其他 E160a 子類當精確 |
| sodium / Sodium | 大小寫一致 |
| 中文中段「蔗糖酯」 | 查中段詞而非只能查首詞 |
| " OR *、% _、單引號 | 不崩潰、不回傳全表、不執行 SQL 注入 |
| 空白、超長、emoji | 安全處理且 UI 流暢 |
| 快速連續查詢、旋轉 | 最終結果對應最後輸入，狀態不丟失 |

## 9. UI/UX 規格

色彩：主色深綠 #17654B、淺綠背景 #EAF4EE、表面 #FFFFFF、文字 #172B24、輔助 #586B62；深色由 Material 3 色彩角色建立並驗證對比。琥珀只表示「資料有條件/尚待確認」，紅色僅限真正錯誤或特定地區有來源的禁用規定，禁止色彩暗示物質有毒。採系統中文 sans-serif、16sp 正文、20sp 小節、24–28sp 頁標題；邊距 16dp，卡片 12–16dp 圓角，觸控 48dp，支援 fontScale 2.0 與 TalkBack；重要標記有文字而非只靠顏色。遵守 edge-to-edge WindowInsets，適配直向/橫向/平板。

### 9.1 導覽

V1 底部「搜尋／分類／設定」，V1.1 加入收藏，V2 加入掃描（最多五個目的地：搜尋、分類、掃描、收藏、設定；歷史放搜尋內）。V3 營養/比較由掃描或設定中的獨立入口進入，不堆滿底欄。返回系統鍵正確，詳情回到原查詢/捲動位置。

```text
搜尋首頁                         詳情頁
┌──────────────────────┐       ┌──────────────────────┐
│ 食品添加物指南          │       │ < 返回    [收藏 V1.1] │
│ [搜尋名稱、E/INS 編號]  │       │ 正式中文名稱            │
│ [分類 ▾] [關注項目 ▾]   │       │ English name / 識別碼  │
│                        │       │ 別名 · 來源版本          │
│ 結果: n 項              │       │ 它是什麼                │
│ ┌──────────────────┐   │       │ 為什麼加入／常見用途     │
│ │ 名稱 / 英文名     │   │       │ 台灣法規 ▾              │
│ │ 功能類別 · 編碼    │   │       │ 其他地區（可展開）       │
│ │ 查看用途及評估     │   │       │ 健康證據／注意事項       │
│ └──────────────────┘   │       │ ADI / 暴露限制          │
│ [搜尋] [分類] [設定]    │       │ 原始來源、評估日期        │
└──────────────────────┘       └──────────────────────┘
```

### 9.2 畫面驗收

| Route | 行為 / 狀態 / 驗收 |
|---|---|
| home | 首屏立即可輸入；顯示資料版本及離線可用；空白查詢顯示分類捷徑 |
| search | 搜尋/清除/提交、結果數、分類/關注篩選、重置；loading/empty/error/retry；鍵盤不擋結果 |
| categories | 顯示 TW 或 Codex 分類系統，清楚區分；每項計數與 drill-down，分類使用 taxonomy 而非自創法律名單 |
| detail/{stableId} | 身分、用途、法規/健康/ADI/來源分節；未知顯示缺口；來源有日期/機構/定位；可複製名稱及編碼 |
| source/{sourceId} | 顯示完整 metadata、節/頁/原文定位、外部原文連結；離線仍可看摘要 |
| settings | 版本、資料快照、涵蓋範圍、授權、隱私、顏色模式、風險分級說明、資料問題回報方式 |
| favorites/history (1.1) | 搜尋、取消收藏、清除全部前確認；歷史可關閉，資料保留 |
| scan (2.0) | 相機/相簿/貼上；辨識後編輯、逐項確認、無匹配或多候選提示 |
| nutrition (2.1) | 確認份量/單位/每份每百克欄位，換算及可復核公式 |
| compare/log (3.0) | 相同基準比較，未知用「—」；可編輯刪除紀錄，無食物好壞排名 |

## 10. V2–V3 詳細規則

### 10.1 OCR 與批次解析

使用 CameraX（ImageAnalysis KEEP_ONLY_LATEST；每個 ImageProxy 必須 finally close）或單張照片；相簿採 Android Photo Picker / SAF fallback。使用 bundled ML Kit Chinese Text Recognition，實機證實首次離線可用；檢查 manifest 合併後權限及 SDK 行為，不宣稱第三方 SDK 絕無網路活動。圖片壓縮控制記憶體；提供裁切、旋轉、低品質重拍與純文字輸入。OCR 不等同確定識別，禁止以近似名稱自動下健康結論。

解析處理中文逗號、頓號、分號、括號及多層複方；保留原字串與偏移、順序。使用 bracket depth tokenizer + 最長名稱比對；別名精確 > 正規化命中 > 模糊候選；相近鹽類、多個候選、括號不平衡均要求確認。字典外內容列未知或一般成分，不能隱藏。confidence_kind 為 exact/alias/ambiguous/unmatched，不捏造機率百分比。

### 10.2 營養換算

輸入每份/每100g/每100mL、份量、每包份數、實際攝取份量。用 BigDecimal 中間計算，最後顯示適度精度。每100g × 食用克數 / 100；每份 × 食用份數；mL 不直接當 g，除非有密度資料。保留 <、≤ 等限定符，未知不是 0，不對被截斷數字做猜測。同時可比較熱量、蛋白質、脂肪、飽和/反式、碳水、糖、纖維、鈉。不能從糖量判定全部為添加糖。若換算食鹽當量：鈉 mg × 2.5 / 1000 ≈ 食鹽 g（明示是常用近似當量，不等於原料食鹽實測重量）。

### 10.3 V3 個人化

關注項目由使用者自選（如鈉/飽和脂肪、特定物質等），僅呈現已核實的提示及營養總量，不要求提供疾病或用藥，也不使用體重/飲食紀錄做極端熱量限制、食物恐懼或診斷。無量化資料不得給紅綠燈或強制禁食。營養紀錄提供手動修正、刪除、選擇性本機匯出；不需要帳號。比較只能以相同單位與基準（例如每100g）對齊；無法轉換的項目提示不可直接比。

## 11. 安全、隱私與資料更新

- V1.0 無相機、儲存、定位權限、INTERNET；V2 相機權限按需求申請，Photo Picker 避免廣泛儲存權限；V3 若要線上更新才加入網路能力，預設手動，仍提供本機檔案匯入。
- DB 置於 app-private storage。明確設定備份規則（預設排除健康/掃描紀錄及原圖），不記錄個人資料、完整 OCR 文字至 logcat。無分析、廣告、帳號。
- 對外僅 launcher Activity exported；provider 不 exported、FileProvider URI grant 限必要範圍。禁止明文 HTTP、WebView 任意 JS；外鏈只允許已核實 https 網域/連結，安全處理無 handler。
- 所有資料包採 source manifest 與 checksum；V1 bundled 檔案完整性壞掉，顯示錯誤/重新安裝提示，不自製無來源資料。
- 同 app 升級時 createFromAsset 只負責首次建立；已有 database 必須用明確 migration 及 catalog content refresh。schema 有變先 migrate，資料版本有變則匯入更新。
- V1–V2 隨 APK 發布新的經審核 catalog payload：驗證 hash、schema compatibility、FK/來源/FTS 後，在 catalog DB 單一 transaction 做 staged upsert、移除或標記退役、重建索引、更新 meta；失敗 rollback。避免替換開啟中的 SQLite DB 主檔。UserDatabase 獨立。
- V3 外部內容更新包包含 canonical manifest（version、schema range、created、source dates、payload size、digest、key id）、payload、Ed25519 簽章；公鑰內建，跨 minSdk 需驗證 provider 或選經審核相容實作；禁止只靠 checksum 當授權。先限制大小/檔名/解壓比、拒絕 traversal，再驗簽與 hash，再 staging。拒絕未簽名、舊版本、schema 不合、重複 ID、來源缺失；簽章私鑰不置 repo。僅允許使用已驗證前版作人工回滾，原子 transaction；紀錄版本、失敗原因，關鍵內容有更新差異。未發佈可用更新服務時只做本機 signed package；不造假 API。

## 12. 測試與驗收

| Suite | 必測情境 |
|---|---|
| Unit | 正規化/編碼/CJK codepoint、SQL/FTS 逸出、ranking、日期效力、ADI/單位/群組、OCR 括號、BigDecimal、錯誤狀態 |
| DB instrumentation | Room schema validate、FK、source per claim、FTS row counts、實際 MATCH 流程、單字/中段/英文、種子 DB 首次安裝、內容更新 rollback |
| Migration | 每個已發行 schema → 新版，MigrationTestHelper 驗證與舊資料 assert、重裝及升級不可清除使用者資料 |
| Compose UI | 搜尋、篩選、詳情、外鏈、返回、設定、空/錯誤/重試、旋轉、深色、fontScale 2.0、TalkBack |
| Offline | 刪除舊安裝後飛航模式首次啟動，V2 bundled OCR 測試，瀏覽外部來源失敗不影響 App |
| Data | 原始列對帳、重複、未生效、group 編碼、ADI 缺失、證據來源、資料授權、未知欄位、禁止 fixture 打包 |
| Security | 無敏感 log、權限最小、惡意查詢/更新包、簽章錯誤、超大影像及檔案、path traversal |
| Release | debug/release R8 安裝、API 26（若保留 minSdk）、一台主流 API 版本、最新穩定 API、Android 17 實機或可用模擬器；記錄未測項 |

效能目標（非保證）：基準機型實體 RAM 4GB 中階 Android 裝置、release build、固定資料快照；冷啟動到可搜尋 p95 ≤ 2s（首次初始化可另量）；去除 200ms 防抖後查詢 p95 ≤ 150ms（全量真實資料、100 次代表性查詢、冷/暖分開）；UI 可輸入不中斷；無 ANR；V1 APK 以 30 MB 內為目標（實際依內容與 ABI），V2 OCR 模型增量記錄。使用 Macrobenchmark / Android Studio profiler，附裝置、樣本、DB 大小、版本及數據。沒有硬體或模擬器時標記 NOT RUN，不寫 PASS。

測試閘：單元與 lint 必過，資料驗證零 blocking issue，儀器/Compose/離線/release 安裝實測結果獨立記錄。安全/資料來源缺失為 release blocker。不得用放寬 assertion 或刪測試來蒙混。

## 13. APK 建置、簽章及發布

### 13.1 官方技術文件

- [Android Architecture](https://developer.android.com/topic/architecture/recommendations)
- [Room Entity / FTS](https://developer.android.com/training/data-storage/room/defining-data)
- [Room 預填資料](https://developer.android.com/training/data-storage/room/prepopulate)
- [Room migrations](https://developer.android.com/training/data-storage/room/migrating-db-versions)
- [MigrationTestHelper](https://developer.android.com/reference/androidx/room/testing/MigrationTestHelper)
- [Compose UI testing](https://developer.android.com/develop/ui/compose/testing)
- [ML Kit Android OCR](https://developers.google.com/ml-kit/vision/text-recognition/v2/android)
- [AGP releases](https://developer.android.com/build/releases/gradle-plugin)
- [Android CLI build](https://developer.android.com/build/building-cmdline)
- [App signing](https://developer.android.com/studio/publish/app-signing)

實際實作時確認對應所選版本的 API 與相容表。禁止猜測最新版本號。

### 13.2 建置流程

Windows PowerShell（Linux/macOS 把 .\gradlew.bat 改為 ./gradlew）：

```powershell
java -version
adb version
.\gradlew.bat --version
.\gradlew.bat :app:lintDebug :app:testDebugUnitTest :app:assembleDebug
adb devices
.\gradlew.bat :app:connectedDebugAndroidTest
adb install -r app\build\outputs\apk\debug\app-debug.apk
# release 需要合法簽章配置且有擁有者金鑰
.\gradlew.bat :app:lintRelease :app:testReleaseUnitTest :app:assembleRelease
# Google Play（若日後有需要）
.\gradlew.bat :app:bundleRelease
```

- ANDROID_HOME 或 IDE SDK 設定，以及與 AGP 相容的 JDK；local.properties 不提交。
- 正式建置用 stable SDK、Gradle wrapper；CI 記錄 commit、toolchain、catalog manifest hash，依賴版本鎖定。
- Release 啟用 R8 與資源縮減、測試 Room/serialization/ML Kit 必要 keep rules。Debug 允許測試 fixture（需明顯標示），release 必須驗證資料不是 fixture。
- Debug APK：app/build/outputs/apk/debug/app-debug.apk；release 的實際名稱依 Gradle variant 決定（未簽章可能為 app-release-unsigned.apk），不能將 unsigned APK 當已簽章可安裝交付。
- release 簽章用使用者持有的 keystore，密碼透過本機安全儲存/CI secret/env 讀取，禁止提交 .jks/.keystore/password。未提供金鑰只交 debug 或 unsigned 並清楚標示，不能私自建立正式身分。
- 以實際 Android SDK build-tools 中的 apksigner verify --verbose --print-certs <apk> 驗證簽章；有需要 zipalign 在簽章前處理，不在簽章後改 APK。
- 驗證 package、versionCode、versionName、target/min API、manifest 權限及憑證指紋、SHA-256（PowerShell Get-FileHash -Algorithm SHA256）。
- 不同簽章不能直接覆蓋安裝；不得建議未備份直接移除正式 App。
- 若有 native libraries，發布前驗證 arm64-v8a/x86_64（模擬器）、16 KB page size 相容性及通路當前要求。

發布檔名建議：FoodAdditiveGuide-v1.0.0-debug.apk / FoodAdditiveGuide-v1.0.0-release.apk；只在驗證後複製到 dist/，附 checksum、build-report、data manifest、changelog、授權說明。未要求發布 Play Store，不自動上傳。

## 14. Definition of Done

- [ ] V1.0 功能、資料契約及中文 FTS 實作完成，所有 P0/P1 逐項追溯。
- [ ] 官方資料快照、授權、來源定位、有效日期、coverage 報告齊備。
- [ ] 健康敘述逐項可追溯、不誇大、缺資料顯示 unknown；不混淆法規/證據/暴露。
- [ ] 可在飛航模式全新安裝使用；資料版本與查詢結果相符。
- [ ] 每一版 schema 匯出、migration 實測、內容升級驗證。
- [ ] 測試與 lint 報告、效能報告和已知限制；缺設備測試標記 NOT RUN。
- [ ] APK 確認可安裝及簽章性質，checksum 正確；README 具可重建指令。
- [ ] release 不含 fixture、祕密、個人資料、未使用權限。
- [ ] 產品正式 package id、簽署身分、發布通路由擁有者確認。

決策預案：V1 起採 minSdk 26、單 module、雙資料庫、FTS4、Material 3 深綠色主題。若官方相容矩陣或使用者需求不同，需記錄決策與影響；不得擅改核心離線/繁中/原生 Kotlin/Room 要求。
