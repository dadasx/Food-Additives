# 驗收紀錄

## 2026-12-28　v1.0.0-preview.2（10001）

### P03 資料

- python3 tools/catalog/amendment.py 及 python3 tools/catalog/preview.py 均 exit 0。三份修正附件共 35 頁。交叉驗證 50 個編號、150 個欄位。雙欄獨立處理跨頁。對照表的施行依據、指定食品及原件字形問題見 [核對報告](upload-report.md)。
- python3 -m unittest discover -s tools/catalog -v，exit 0，21/21，無跳過。覆蓋 SHA-256、原件、續頁、來源定位、公布日與延後部分、19 項鎂、11 項鉬、棕櫚蠟、亞硒酸鈉及香料。對照表的數字與單位保留並核對，不作個人攝取建議。
- 獨立目錄以 7z、CSV 與三份 PDF 重建。首次缺少 py7zr，exit 1。載入已安裝的 py7zr 1.1.0 後依 [資料工具說明](../tools/catalog/README.md) 重跑 law.py、amendment.py、preview.py，exit 0。cmp 確認 catalog.db、manifest.json、amendment-20250507.json、law-audit.json、preview-validation.json 五份完全相同。
- python3 tools/catalog/catalog.py --file "$FILE" --format csv --gate，FILE 指向 61_2.csv。exit 2，BLOCKED，正式資料與授權、有效版本、常見用途及健康證據仍待審。asset_written=false，未替換正式庫。這 50 個修正編號與規格要求的常見用途及證據 0/50 是兩組不同的驗收項目。

### P04、P05 主機測試

完整 Gradle 命令與 APK 校驗碼見 [建置報告](build-report.md)，exit 0。JVM 與 Robolectric API 35，Debug 28/28、Release 23/23，均無跳過、錯誤或失敗。lintDebug 及 lintRelease 各 0 errors、6 warnings，均為相依套件更新提示。共用測試涵蓋修正日前無法回推、公布日起生效、延後施行前一天與當日、舊文轉歷史及新編號無舊文。Debug 測試從 Room 讀取快照，驗證所有 50 個編號在 2027-07-01 起的結果與原文，並檢查日期前後的水果、鎂、硒、香料、磷酸鈉。Compose 測試從修正清單進入檸檬酸鎂、展開類別備註、返回及從搜尋開啟棕櫚蠟，原有主題、搜尋、合法外部網址與錯誤狀態測試亦通過。

### P06 兩台 API 26 x86 軟體模擬器

Android 8.0，480 × 800，關閉 Wi-Fi，飛航 1，行動數據 0，預設網路 none。以下命令分別指定對應的 ANDROID_SERIAL。採用 AndroidJUnitRunner 直接執行，保留升級狀態，未另執行會卸載套件的 connectedDebugAndroidTest。

```bash
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb install -r -t app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk
adb shell am instrument -w -r com.foodadditiveguide.app.test/androidx.test.runner.AndroidJUnitRunner
adb shell am start -n com.foodadditiveguide.app/.MainActivity
```

1. Guide26FirstUpload 由工程版 10000（tw-index-876e038e）覆蓋至 10001。兩次安裝均成功。首次讀取時畫面仍顯示「正在讀取」，此時擷取的資料仍是舊版，不列作成功。完整啟動後重新取樣，讀得 tw-index-3cbd3e9c。升級前後 additive、category、additive_category、search_document 四表逐列一致。
2. 儀器測試 exit 0，OK (5 tests)，99.67 秒。驗證原生 SQLite 與 FTS、外鍵、深色設定、快速導覽、非空種子庫與實際修正資料。
3. 獨立測試機 Guide26LawTest 僅移除先前的專用測試副本，確認套件不存在及無網路。adb install 不帶 -r 回報 Success，第一次啟動讀到 730 組與修正入口。啟動前後均無網路。兩機開機時 Android System UI 曾提示無回應，選擇等待後確認畫面可操作。這個系統程序的提示發生在軟體模擬環境，未以此估算實機效能。
4. 兩機皆從 run-as 讀回目錄及 WAL，integrity_check 為 ok、外鍵無錯。實際目錄的中繼資料、50 個修正編號、730 組名稱、804 筆分類關聯、18 類、730 筆搜尋文件、41 來源與 2,799 筆出處關聯均和 APK 內資產吻合。
5. 手動點選「含尚未生效 37」，進入 07-071，確認列舉水果標示自 2025-05-07 起，糖果等新限量仍標示尚未生效。由日期選擇器選 2027-07-01 後，新限量改列現行、舊文列歷史。返回清單後日期維持 2027-07-01，待生效數為 0。按「回到今天」後回到台灣當天 2026-12-28，待生效數還原為 37。見 [篩選](screenshots/changes.png)、[施行前](screenshots/periods.png)、[施行後](screenshots/cutover.png)。

### 尚未驗收

正式內容、正式簽章與通路發布仍 BLOCKED。其餘 NOT RUN 包括 Android 17、主流實機、TalkBack、平板、實機 p95 效能、全量別名與識別碼、官方站點回應及最新版本覆核。既有缺口詳見 [驗收矩陣](acceptance.md)。舊報告的檔名和測試數對應其各自版本。

## 過往紀錄

## 2026-12-28　完整附表與分期施行　1b55eed 工作樹

### P03　附件與資料閘

- 先以 py7zr 校驗並解開使用者交付的 7z，逐檔核對 SHA-256。python3 tools/catalog/law.py、python3 tools/catalog/preview.py 各 exit 0。804 筆全數對帳，92 筆跨頁，四項格式化文字均相符 620 筆。全批結果與假設見 upload-report.md。Debug 索引 730 組，FTS 730 筆，integrity_check ok，外鍵錯誤 0，沒有 WAL 或 SHM 旁檔。
- 另將原始碼包解開至獨立目錄，使用 law.py --archive "$ARCHIVE" --csv "$FILE" 及 preview.py 由原件重建，再以 cmp 比對 Debug catalog.db 與 law-audit.json，均逐位元一致，exit 0。
- python3 -m unittest discover -s tools/catalog -v 首次 exit 1，新測試跳過條件誤用路徑下標。修正後 exit 0，17/17，含原件核對、名稱前綴、跨頁、編號、重複標頭、延後日期邊界及例外條件檢查。
- python3 tools/catalog/law_workbook.py dist/law/annex-comparison.xlsx exit 0，重開工作簿驗證 6 張表、804 筆、144 個差異欄位或去重備註、15 個施行範圍、513 個標頭、36 筆檔案及無公式。核對表與公開程式碼分開。
- curl -fsSL 讀取全國法規資料庫 L0040084，普通及提高權限均 exit 22，403。使用者提供的第 1 至 4 條與生效說明保留轉錄狀態。python3 tools/catalog/catalog.py --file "$FILE" --format csv --gate exit 2，來源、授權、品項逐筆審核、法規版本與常見用途證據仍 BLOCKED。FILE 為相同內容的 61_2.csv。validation.json 的 asset_written=false，無寫入正式庫。

### P04、P05　主機

- 完整 Gradle 命令見 build-report.md。第一次 Debug 21/22，UploadFlowTest 同時找到搜尋欄與結果的「棕櫚蠟」。選取結果列時排除編輯欄，保留提示、日期及來源斷言，增測設定時間表展開收合。
- 重跑 exit 0。Debug 23/23，Release 19/19，均 0 failures、0 errors、0 skipped。兩個 lint 各 0 errors、6 項版本更新提醒。Robolectric API 35，Room / SQLite 查驗舊版 53 個定位仍保留，另確認附表二 § 16002、三個限定用途及 2022 年例外。既有搜尋、分類、分頁、未知欄位與網址限制測試通過。

### P06　Android 8.0 API 26 x86，480 × 800，TCG

- Guide26FirstUpload 先讀得 tw-index-f4f70b0a，730 組、53 筆附表一。adb install -r Debug 及 adb install -r -t 測試 APK 都為 Success。飛航開、行動數據關、Wi-Fi disabled，預設網路 none。
- 首次截圖遇 Android System UI 無回應，當時資料仍是先前版本。選擇等待。adb shell am instrument -w -r com.foodadditiveguide.app.test/androidx.test.runner.AndroidJUnitRunner 通過 5/5，85.358 秒，檢查 runner 成功字串 exit 0。包含原生 FTS 與外鍵、深色、快速導覽、非空 seed 及附件索引查詢。未使用會卸載 App 的 Gradle 連線包裝命令。
- 再次啟動確認裝置目錄已更新至 tw-index-876e038e，integrity_check ok、foreign_key_check 無錯。比對更新前後 additive、category、additive_category、search_document 四表完全相同。新庫有 784 筆品名相符、20 筆候選、407 筆規格定位及 564 筆去重施行提示關聯。飛航時搜尋 Carnauba 得到棕櫚蠟一項，畫面可見差異、兩個施行日期與 § 07071。截圖及初次問題見報告壓縮檔。
- 全新專用 AVD Guide26LawTest。首次設定飛航時系統拒絕直接廣播，Wi-Fi 仍連線，這次安裝不列入驗收。等待 System UI 恢復，在裝置設定關閉 Wi-Fi。僅移除這台新建測試機尚未啟動的測試副本。確認沒有套件、飛航 1、行動數據 0、Wi-Fi disabled、預設網路 none 後，adb install 不帶 -r 回報 Success。首次啟動畫面顯示 730 項，裝置庫完整性 ok，內容版本和兩附表筆數相符，啟動後複核仍無網路。驗收腳本 exit 0。

### 驗收界線

- 未通過正式資料閘，804 筆仍待審，健康用途與證據 0/50。已整理施行日期，尚缺前版對照及完整法規效力審查。未驗證外部規格檔實際下載。未增加健康、ADI、E 或 INS 主張。
- NOT RUN 包括本次未簽 R8 產物安裝、正式簽章與發行、Android 17、主流實機效能與人工 TalkBack 等。其餘缺口見 acceptance.md。

## 歷史紀錄　preview.1 及先前工程版

## 2026-12-28　使用者附件　P03–P06

以本次 build-report.md 及 upload-report.md 所列 SHA-256 為準。原始紀錄見報告壓縮檔 annex/、jvm/ 及 data/。先前空庫失敗保留在歷史區。

### P03　資料
- python3 tools/catalog/catalog.py --file "$FILE" --format csv --normalize-only exit 0，FILE 為收到的 61_2.csv。804 筆、7 欄、0 筆完全重複，0 筆排除，804 筆需審核。原始內容與欄內換行留存於工作區。
- python3 tools/catalog/annex.py 加本次 6 個原檔路徑 exit 0。另以已保存快照重跑 exit 0。5 份 PDF 去重為 3 份，印刷頁 130–137，續頁 3 筆。53 筆名稱定位及 4 欄格式化對照皆一致。未核實生效日期。
- python3 tools/catalog/preview.py exit 0，兩次生成的資料庫摘要相同。730 組名稱，18 類，804 筆關聯。integrity_check ok，FK 錯誤 0，FTS 及文件各 730，無殘留 WAL／SHM。
- python3 -m unittest discover -s tools/catalog -v exit 0，12/12，含原始檔交叉核對、拒絕錯欄、PDF 續頁、檔案路徑及禁止對正式資料套用待審索引。
- python3 tools/catalog/catalog.py --file "$FILE" --format csv --gate exit 2，BLOCKED。正式資料需核實來源和授權、審核品項、法規效力、常見用途與證據 0/50。未覆蓋 main。Validation 記載的暫存庫 asset_written=false。

### P04–P05　搜尋與畫面
- 初次 assembleDebug、assembleDebugAndroidTest exit 0。第一次完整 Gradle 任務 exit 1，Debug 19/21。UploadIndexTest 回傳例外物件，JUnit 要求 void，明訂為 Unit。UploadFlowTest 返回時舊 UI 元件失效，改為重新定位並捲至搜尋框，再斷言保留文字。保留全部條件與原始失敗 XML。分類增至 18 類，既有測試先捲動再驗官方入口。小螢幕標題換行，將線上查證移至篩選列。
- 以上修正後同一組命令 exit 0。Debug 21/21，Release 19/19，無錯誤、失敗或跳過。兩變體 lint 各 0 errors、6 依賴版本提醒。Robolectric API 35，原生 SQLite 讀取 Debug 索引查「蔗糖酯」、磷酸、Sodium、玉米糖膠及 Xanthan Gum，檢驗分頁、分類、來源與拒絕附加主張。Compose 查詳情、官方入口、規格連結 Intent、返回狀態通過。瀏覽器只收到目標連結，未附搜尋框查詢參數。
- 抽測 CSV 第 452 筆的規格 URL，curl 在一般及提高權限環境均 exit 56，CONNECT 403。實際檔案內容與線上可達性 BLOCKED。未宣稱其餘連結有效。

### P06　安裝與驗收
- API 26 x86，480×800，TCG。先由前次空庫版本以 adb install -r 升級至本輪第一版 Debug，實際顯示 730 組。再安裝修正後 Debug 及測試 APK（adb install -r -t），皆 Success。測試 APK SHA-256 為 b38b11b69d5811ed3c556322225bc7c87b5dbf5015d37ce1c0b6e0413aeccf32。
- 舊裝置飛航模式下執行 adb -s emulator-5554 shell am instrument -w -r com.foodadditiveguide.app.test/androidx.test.runner.AndroidJUnitRunner，runner 56.605 秒，5/5，檢查成功字樣 exit 0。包含原有四項及 UploadIndexTest，SeedTest.bundledCatalog 的非空斷言原樣通過。這僅驗證測試索引，正式資料驗收仍 BLOCKED。未另用會管理卸載的 Gradle 包裝命令。

- 新裝置 Guide26FirstUpload 開機時 System UI 與 system 遲滯，等待後恢復。安裝前確認 pm list packages 無 App、airplane_mode_on=1、Wi-Fi disabled、mobile_data=0、預設網路 none。adb -s emulator-5556 install app/build/outputs/apk/debug/app-debug.apk 回覆 Success，am start 啟動，logcat Displayed +9s607ms。首次啟動仍無預設網路，私有目錄有 catalog.db，畫面顯示 730 項。輸入 Sucrose Fatty 得到唯一結果脂肪酸蔗糖酯。480×800 裝置上鍵盤展開時會遮住結果。先收起鍵盤再點選，可查到附表一第 16 類 002、第 131 頁。截圖見 annex/first-home.png、keyboard.png、query.png、detail.png 及 locator.png。
- 本輪 R8 未簽檔以 SDK Debug 憑證另簽本機測試副本。apksigner verify exit 0，adb -s emulator-5554 install -r 成功，MainActivity 正常啟動，附圖 annex/r8.png 顯示 unavailable-1，未載入 Debug 待審索引。
- 仍未執行正式簽署、Android 17、實體機效能、TalkBack 及全量已審核資料驗收，詳見 acceptance.md。未驗證實際線上 PDF 開啟。正式發行仍受資料及審核阻擋。

## 前次空庫測試紀錄（歷史）

日期 2026-12-28。以下命令從專案根目錄執行。D 表示 `./gradlew :app:assembleDebug :app:testDebugUnitTest :app:lintDebug`。除另註外，測試數為 JVM 測試（含 Robolectric API 35），無跳過。NOT RUN 不視為通過。

## P01
- Gradle 8.13 `:app:tasks` 及 `./gradlew --version` 均 exit 0。D 首輪 exit 0，2 項通過（版號、Compose 啟動畫面及教育提醒），lint 0 errors / 6 warnings。補 Android 12 資料排除規則，依 Kotlin 相容表調整至 2.3.10。
- 首輪 APK SHA-256 043c2ed3190c697102c1f6535de30f265fcceddae07c4f9f6e9518b7c6fcb087。apksigner verify exit 0，v2。adb devices 初次無法寫 HOME，改用工作區後 exit 0，裝置清單空白。安裝 NOT RUN。
- D --write-locks（Kotlin 2.3.10）exit 0，2/2，APK SHA-256 72385b16105a41bd07ee967c143c2f233c9caad79f2cdd8ac0eceffbdc373bfc。備份規則於下一次完整重建複驗。

## P02
- :app:compileDebugKotlin exit 0，匯出 schema 1。D :app:assembleDebugAndroidTest --write-locks 初次 exit 1（RoomDatabase 不支援 use），改 finally 關閉，重跑 exit 0。4/4，新增 native SQLite FK 拒絕孤兒、nullable、多規則來源、精確小數。debug APK SHA-256 a6bde7c63dd650cce601efa9741872501980807f0ff09d6a8e790cfde57dc20e。
- 儀器 APK 已編譯，無裝置執行 NOT RUN。無先前發布 schema，跨 schema migration 不適用。內容升級另測。

## P03
- python3 tools/catalog/snapshot.py TW-OD、TW-LAW 各 exit 1，CONNECT 403。其他國際來源未核實。python3 tools/catalog/catalog.py --unavailable --gate exit 2，官方快照、有效規則、已審核資料及常見 50 筆均 BLOCKED。data/reports/validation.json 記錄空庫檢查，非全量資料結果。
- python3 -m unittest discover -s tools/catalog -v exit 0，4/4（CSV/JSON、schema 漂移、實體 FTS 重建及回滾、Unicode）。D exit 0，5/5，新增 Room createFromAsset、內容升級、錯誤 rollback。debug APK SHA-256 da1c64328473f590205e2685d75a6ec10bdff2f47df3c6c8560cdd6ed281c017。

## P04
D 初次 exit 1（混合參數陣列型別），指定 Any 後重跑 exit 1（12 項中 2 項失敗，蔗糖酯、玉米糖膠複合詞漏查）。改以 SQLite FTS4 空白隱含交集，保留全部斷言，D exit 0，12/12。涵蓋規格 8.2 查詢字串、單字、別名去重、混合中英文、CAS、編碼子號、單一分類與標籤、43 列跨頁、日期、逸出。原始碼測試僅驗字串，未宣稱真實同義或編號。debug APK SHA-256 9b60bc81a75c797c12e2ea804c9223ed0ce22238c6d955acb0a4c6ce3b41fc62。

## P05
- D 初次 exit 1，區域資源少 82 筆。補全 values-zh-rTW 後 D :app:assembleDebugAndroidTest --continue exit 0，15 項通過。
- 擴增至 19 項後 exit 1，QueryStateTest 在等候背景取消期間未推進 Robolectric 時鐘，改用 idleFor 讓防抖的虛擬時間前進，原斷言保留。下一輪 19/19，含設定、清除、切換頁籤、快速輸入、狀態還原、長標題、2 倍字級、深色、未知、重試、外鏈白名單及來源。
- tools/check_apk.py 發現 debug 的 ComponentActivity 與 AndroidX ProfileInstallReceiver 額外 exported。將前者設為非公開並移除後者的 Manifest 宣告，重新檢查僅 MainActivity 公開。lint 因 receiver 原先僅在 runtimeClasspath，移除標記報 MissingClass，補同版明確依賴供編譯期檢查。
- 最後 D :app:assembleDebugAndroidTest --write-locks --continue exit 0，90 tasks，19/19，lint 0 errors / 6 warnings。tools/check_apk.py exit 0，debug SHA-256 2d2b0fd1751c333601dc02984a5118a518d69aac3f8333fd09ed4842e9ef78dd。裝置測試另見 P06。

## P06
- `./gradlew :app:assembleRelease :app:testReleaseUnitTest :app:lintRelease --continue --write-locks --no-daemon` 初次 exit 1。R8 組裝完成，Release 測試 16/19，3 項單獨畫面測試找不到 debug 才有的 ComponentActivity。改由 Robolectric ShadowPackageManager 在測試時註冊，正式 APK 不暴露測試入口。
- `./gradlew :app:assembleDebugAndroidTest :app:assembleDebug :app:testDebugUnitTest :app:lintDebug :app:assembleRelease :app:testReleaseUnitTest :app:lintRelease --write-locks --write-verification-metadata sha256 --offline --continue` exit 0。兩變體各 19/19、各 0 lint 錯誤。相同任務移除兩個 write 選項，以正常相依性校驗重建，exit 0。完整 lint 已執行，AGP 略過重複的 lintVital 子任務。
- API 26 x86，480×800，240 dpi。TCG 首次開機約 199 秒。系統 UI 在系統初始化有一次未回應，等待後恢復。直接發送 AIRPLANE_MODE 廣播被 Android 拒絕（255），在設定頁確認飛航且手動關閉 Wi-Fi。首次安裝前 get global airplane_mode_on=1，wifi_on=0，mobile_data=0，Active default network 為 none。
- 首輪 `adb install -r app/build/outputs/apk/debug/app-debug.apk` Success。adb shell am start -W 回報 timeout，系統隨後記錄 Displayed +38s700ms。截圖確認離線可開啟首頁與缺口說明，run-as 確認本機 catalog.db。這是 TCG 冷啟動，不能當實機 p95。原始預載檔無 WAL/SHM，Room 開啟後私有工作庫產生 WAL 屬正常。
- `adb install -r -t app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk` Success。直接執行 `adb shell am instrument -w -r com.foodadditiveguide.app.test/androidx.test.runner.AndroidJUnitRunner`，shell exit 0 但 runner 明示 FAIL。130.786 秒，4 項通過 3、失敗 1、跳過 0。DeviceDbTest.nativeFtsAndForeignKeys 與 FlowsTest 兩項通過；SeedTest.bundledCatalog 在結構驗證後非空斷言失敗，原因是無核實來源，保留斷言。
- 小螢幕第一次顯示鍵盤遮擋資料提示，改 stateAlwaysHidden、進入畫面清除自動焦點、縮短 placeholder。後續覆蓋安裝與重驗結果另列。
- 最終畫面修正後以 build-report.md 命令在既有快取離線重建，exit 0。讀取當輪兩個 XML 集，Debug 19/19、Release 19/19，失敗、錯誤、跳過皆為 0。兩變體各 0 lint errors / 6 warnings，均為更新版本提示。資料工具最終 6/6，另驗未來、歷史日期與拒絕把未知 ADI 填成零。
- APK `3e3c9ed1…` 在無預設網路的 API 26 以同憑證 `adb install -r` 覆蓋安裝，未移除原 App。實際截圖顯示資料版號、0 項與缺口說明。旋轉至 800×480 並返回直向，畫面保留搜尋、分類與導覽。橫向小螢幕首屏高度有限，下方內容須捲動。未實測非空結果的捲動復原。
- 最終 API 26 飛航重跑，直接使用已安裝且相同 SHA-256 的測試 APK（e71c5196c68043dfa0f117e37e5001d6357b4086f24d4cad715828b138e68fe5），AndroidJUnitRunner 44.897 秒，4 項執行、3 PASS、1 FAIL、0 skipped。驗收腳本檢查 runner 的成功標記，exit 1。SeedTest.kt 第 19 行仍因沒有已審核項目失敗。其餘三項通過。完整輸出在報告包 api26/instrument-final.txt。未另外執行 Gradle connectedDebugAndroidTest 包裝，已直接運行所有測試。
- 最終重查 data/curated/registry.json 的 9 個入口，包括政府開放資料、全國法規及 WHO、FAO、EU、EFSA、FDA，全部 CONNECT 403。檔案見報告包 checks/access.json。資料來源、常見 50 筆、非空查詢內容與條件驗收仍 BLOCKED。
- NOT RUN 項目見 acceptance.md 及 performance.md。包括 TalkBack、Android 17、正式簽章安裝、實體機效能與真實資料之完整更新。測試紀錄中的系統時間、依賴版本及 SHA-256 僅指這次雲端工作區。
- R8 未簽 APK 的測試副本以 SDK Debug 簽章，apksigner verify exit 0。飛航模式下 `adb install -r` Success，啟動後 mCurrentFocus 為 MainActivity，截圖確認顯示首頁與 0 項提示（api26/r8-local.png）。僅驗 R8 啟動，並非正式憑證安裝或全量內容驗收。
