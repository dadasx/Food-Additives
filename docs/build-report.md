# Food Additive Guide 建置報告

## 2026-12-31（台灣）　GitHub 預發布驗證

[預發布頁](https://github.com/dadasx/Food-Additives/releases/tag/v1.0.0-rc.1) 對應標籤 v1.0.0-rc.1、原始碼 030006fc7a4abd8602dcf37a26bbb8d6a8ad7587。共 182 個檔案，依 Git 屬性檢出後均與先前驗收的原始碼包相同。沿用下方已驗收的 Debug 成品，未重編或更換簽章。

- GitHub 附件主機回覆 HTTP 401，改沿用[版本下載分支](https://github.com/dadasx/Food-Additives/tree/downloads-v1.0.0-rc.1)（b962eb7eb78ec96210d29d9f5cbea40a9858b717）。預發布頁首直接連到 [APK](https://raw.githubusercontent.com/dadasx/Food-Additives/downloads-v1.0.0-rc.1/FoodAdditiveGuide-v1.0.0-rc.1-debug.apk) 和 [SHA256SUMS.txt](https://raw.githubusercontent.com/dadasx/Food-Additives/downloads-v1.0.0-rc.1/SHA256SUMS.txt)。未上傳未簽章的 Release。
- GitHub API 確認 prerelease=true、draft=false。公開頁、APK 及校驗檔皆回覆 HTTP 200。下載後以 cmp、sha256sum -c SHA256SUMS.txt 比對成功。從專案根目錄執行 python3 tools/check_apk.py dist/github/v1.0.0-rc.1/retrieved/FoodAdditiveGuide-v1.0.0-rc.1-debug.apk 通過。憑證與 preview.2 相同，安裝測試和未完成條件見[測試報告](test-report.md)。

## 2026-12-30（台灣）　1.0.0-rc.1　10003

基準 468a49f 的未提交工作樹。com.foodadditiveguide.app，minSdk 26、compileSdk 與 targetSdk 36，JDK 17、Gradle 8.13、Build Tools 35.0.0。沿用已鎖定的相依套件。原始碼包可直接用已附的 Room 資產編譯，不含下載的 SDK、私鑰或外部原始論文。

```sh
./gradlew --offline --console=plain --max-workers=2 :app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest :app:lintDebug :app:assembleRelease :app:testReleaseUnitTest :app:lintRelease --continue
python3 tools/check_apk.py app/build/outputs/apk/debug/app-debug.apk
python3 tools/check_apk.py --unsigned app/build/outputs/apk/release/app-release-unsigned.apk
```

三項命令皆 exit 0。最終 Gradle 執行 3 分 35 秒。首次建置尚無本機依賴時去掉 --offline。產物在 dist/rc/，完整檔案摘要見同目錄 SHA256SUMS。

| 產物 | 位元組 | SHA-256 |
|---|---:|---|
| FoodAdditiveGuide-v1.0.0-rc.1-debug.apk | 14,465,734 | `c3a8a2b12e062bf80912a117a7daea8a6a75f626704bddf89b87c275bbc5edba` |
| FoodAdditiveGuide-v1.0.0-rc.1-release-unsigned.apk | 2,606,773 | `94eef4b0716a3ebdf760029600414672dd85600ad4173eba5f5d998d764eb226` |
| catalog.db · tw-49a943674e3c | 4,165,632 | `ee7f7a09a51d5d28bcd05780bd12625fb181dc7588d0644af8cff49b76e5187c` |

- Debug 通過 SDK apksigner v2 驗證。憑證 SHA-256 為 `91d2633d2bf31c702e7d7e247f515d1c0a1697d07ec6eb28deda8b1b6a4c3646`，與 preview.3 相同。原機同簽章可用 adb install -r 覆蓋。正式簽章及上架未執行。
- Release 已開啟 R8 和資源縮減。未簽檔案不可直接安裝。為測試另製僅供本機驗收的副本，使用既有 SDK Debug 金鑰，副本 SHA-256 為 `b828d67d16af3a97b8075130e89a2a1f09bd25244244bb2cc8b3bbc17ffb8f8e`。原始 Release 檔案仍未簽章。副本與私鑰不隨包交付。
- 三份 APK 均以 tools/check_apk.py 核對版本、SDK、清單、CRC、ZIP 及 64 位元 ELF 對齊、夾帶檔案、目錄雜湊及 Release 預覽隔離。使用 aapt、apkanalyzer、zipalign，已簽版本另驗 apksigner。只有應用程式自己的 DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION，無 Android 平台權限。對外元件僅 MainActivity，停用備份及明文傳輸。
- [本版資料說明](edition-rc1.md) 及 [裝置驗收](test-report.md) 列出未完成條件。完整來源不含 data/raw 及 data/normalized。資料庫由本機已取得的原件重新產生，第二次比對 SQLite 和 manifest.json 位元均一致。

## 2026-12-30（台灣）　1.0.0-preview.3　10002

以 468a49f 工作樹編譯。套件 com.foodadditiveguide.app，minSdk 26，compileSdk 與 targetSdk 36，JDK 17、Gradle 8.13、Build Tools 35.0.0。未改動依賴鎖。工具安裝與重建見 [README](../README.md)。

```bash
source /workspace/android/activate
./gradlew --offline --console=plain --max-workers=2 :app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest :app:lintDebug :app:assembleRelease :app:testReleaseUnitTest :app:lintRelease --continue
python3 tools/check_apk.py app/build/outputs/apk/debug/app-debug.apk
python3 tools/check_apk.py --unsigned app/build/outputs/apk/release/app-release-unsigned.apk
python3 tools/catalog/export_uses.py
```

Gradle exit 0，用時 2 分 52 秒。158 項任務，34 項執行、124 項無變更。兩個套件檢查均 exit 0。已核對 manifest、權限、目錄摘要、ZIP 與 64 位元 ELF 16 KB 對齊。無 INTERNET 或相機權限。外部網頁交由瀏覽器處理。SDK Android Debug 憑證 SHA-256 為 `91d2633d2bf31c702e7d7e247f515d1c0a1697d07ec6eb28deda8b1b6a4c3646`，apksigner v2 通過。

|產物|bytes|SHA-256|
|---|---:|---|
|dist/uses/FoodAdditiveGuide-v1.0.0-preview.3-debug.apk|14,086,138|b318d44abc9a82d7d4745308ba9bb3ca2d09389b2891c13af93826edace96901|
|app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk|1,183,304|2682c537521e2a06c5d2586b16c4328628aae234e45946e04e3613147a8adfa5|
|app/build/outputs/apk/release/app-release-unsigned.apk|1,844,253|17d372b9b68d52baef34486db26db863502ccbcea6a126fcfc56152d44779612|
|app/src/debug/assets/catalog/catalog.db|1,916,928|15d8fb83c3aff95052ab5cbd4647ac5391230f1bce8c3b597ea937b0231fcbfb|

供安裝的是 Debug 預覽。測試 APK 僅供 instrumentation。R8 Release 未簽章，沿用 unavailable-1 空目錄，無待審用途，不可安裝或發布。正式資料閘 exit 2，詳見[驗收](test-report.md)。目前 GitHub 既有預發布未變動。工作版原始碼含 Gradle wrapper、Room schema、兩套目錄資產、資料工具及設計 Skill。資料重建另需[原始快照](../tools/catalog/README.md)，原件、開發環境、快取、私鑰不隨源碼包散布。自行重編若使用不同 Debug 憑證，不能直接覆蓋此包。

## 2026-12-28　v1.0.0-preview.2

以 1b55eed 為基準，applicationId 為 com.foodadditiveguide.app，versionName 1.0.0-preview.2，versionCode 10001。支援 API 26 以上，compile 與 target SDK 36，JDK 17，Gradle 8.13，Build Tools 35.0.0。依賴鎖檔沿用。安裝檔在 GitHub 的 downloads-v1.0.0-preview.2 分支及本機 dist/github/v1.0.0-preview.2/。

```bash
source /workspace/android/activate
./gradlew :app:assembleDebugAndroidTest :app:assembleDebug :app:testDebugUnitTest :app:lintDebug :app:assembleRelease :app:testReleaseUnitTest :app:lintRelease --offline --continue --console=plain
python3 tools/check_apk.py app/build/outputs/apk/debug/app-debug.apk
python3 tools/check_apk.py --unsigned app/build/outputs/apk/release/app-release-unsigned.apk
```

完整 Gradle 命令 exit 0，3 分 25 秒，158 項任務，67 項執行、91 項無變更。兩個套件檢查皆 exit 0。apksigner verify --verbose --print-certs 通過，SDK Android Debug 憑證 SHA-256 為 91d2633d2bf31c702e7d7e247f515d1c0a1697d07ec6eb28deda8b1b6a4c3646，APK Signature Scheme v2。兩變體均經 aapt、apkanalyzer、zipalign、CRC、資料資產與 16 KB 原生程式庫對齊檢查。無 android.permission.* 權限，僅 MainActivity 對外，未見金鑰或 fixture。Debug 與 Release 目錄隔離。

|檔案|bytes|SHA-256|用途|
|---|---:|---|---|
|FoodAdditiveGuide-v1.0.0-preview.2-debug.apk|13414493|2d1480ba85607d7599a2ee13bba987903d196750e38f7814ea68333a7eef4f77|可安裝，SDK 測試簽章|
|app/build/outputs/apk/release/app-release-unsigned.apk|1804085|f7e3e41c060d33ffcb1a0ac1d34dfe0de1482acb1abf16c51c90675fcd1e0b58|R8，正式資料閘未通過，未簽署，不可安裝|
|app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk|1171246|6b190ea73bad55732e70aa4b653481d94f1ded1125d1b11973cf10050a445176|AndroidJUnitRunner|
|app/src/debug/assets/catalog/catalog.db|1536000|188b9d7781da95d01b4c487963ed08a4fffd06e3c16980f6df37a4504ba54d3c|tw-index-3cbd3e9c，schema 1，FTS 版 1|
|app/src/main/assets/catalog/catalog.db|253952|dabda5f1e74a65d25e225b5ac3cbda4ab35d00ee3e648944cdcc544c95b39a30|unavailable-1，未載入預覽資料|

無正式金鑰，未發布未簽署的 Release 套件或提交至商店。GitHub 附件主機 uploads.github.com 連線回覆 403，預發布頁連至版本下載分支。下載 ZIP 和 APK 請依該分支 SHA256SUMS.txt 驗證。建置時間及位元組數只代表此次建置。

## 先前工程紀錄

## 2026-12-28　附表與分期施行索引　未發布

基於 1b55eed 工作樹，com.foodadditiveguide.app，1.0.0 (10000)，minSdk 26，compile/targetSdk 36。JDK 17、Gradle 8.13，詳見 toolchain.md。維持原工程版號，改用內容版本 tw-index-876e038e 觸發目錄更新。裝置無需卸載原測試版。

```bash
source /workspace/android/activate
./gradlew :app:assembleDebugAndroidTest :app:assembleDebug :app:testDebugUnitTest :app:lintDebug :app:assembleRelease :app:testReleaseUnitTest :app:lintRelease --offline --continue --console=plain
python3 tools/check_apk.py app/build/outputs/apk/debug/app-debug.apk
python3 tools/check_apk.py --unsigned app/build/outputs/apk/release/app-release-unsigned.apk
```

第一次 Gradle 執行 exit 1，原因為一項新增的畫面測試誤選搜尋框。修正後同命令 exit 0，35 秒，158 個任務，其中 8 個執行、150 個無變更。兩個套件檢查各 exit 0。CRC、清單、私鑰、fixture、資產一致性、16 KB zipalign 與 ELF 對齊皆通過。無 android.permission.*，僅 MainActivity 對外。Debug 使用 SDK 測試憑證，apksigner 驗證 v2 簽章通過，憑證 SHA-256 為 91d2633d2bf31c702e7d7e247f515d1c0a1697d07ec6eb28deda8b1b6a4c3646。

|檔案|bytes|SHA-256|用途|
|---|---:|---|---|
|dist/law/FoodAdditiveGuide-1.0.0-law-debug.apk|13866218|afbec8e414b9a558e70f05813e3337b8c8e0e4b2fef5e94cb03979871909078d|可安裝，API 26 離線新裝及覆蓋通過|
|dist/law/FoodAdditiveGuide-1.0.0-release-unsigned.apk|1778553|489357e2e5c7b384a143259160eb00660822bb3e95b3184a4552006e839e4b2a|R8 未簽署，無正式資料，不可直接安裝|
|app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk|1168372|98c16436d93696eea32b3f5f9518bb1615cf27dce956ad4deaa1d1794b4fec45|AndroidJUnitRunner 測試 APK|
|app/src/debug/assets/catalog/catalog.db|1613824|876a665ff673966df6c8c04f23dbb9eb7047054baf47d185c2176f48bdc2b76a|Debug，schema 1，索引版 1|
|app/src/main/assets/catalog/catalog.db|253952|dabda5f1e74a65d25e225b5ac3cbda4ab35d00ee3e648944cdcc544c95b39a30|Release 沿用 unavailable-1|

沒有產生正式金鑰、發布或變更 GitHub preview.1。原始碼包含重建 App 所需的索引和 Gradle Wrapper。原始附件、含原文的工作表和簽章金鑰不進原始碼包。測試結果及待辦見 test-report.md。

## 歷史紀錄　上一次 GitHub 版本

## 2026-12-28　附件版交付

工作區 /workspace/Food-Additives，建置基準 262b1a8，對應 GitHub 預發布標籤 v1.0.0-preview.1。com.foodadditiveguide.app 1.0.0 (10000)，minSdk 26、compile/target 36。工具鏈同下方版本組合。執行下列建置及套件檢查皆為 exit 0。離線建置 2m52s，158 個任務，47 executed，111 up-to-date。Debug 是唯一供安裝的測試版。

```bash
source /workspace/android/activate
./gradlew :app:assembleDebugAndroidTest :app:assembleDebug :app:testDebugUnitTest :app:lintDebug :app:assembleRelease :app:testReleaseUnitTest :app:lintRelease --offline --continue --console=plain
python3 tools/check_apk.py app/build/outputs/apk/debug/app-debug.apk
python3 tools/check_apk.py --unsigned app/build/outputs/apk/release/app-release-unsigned.apk
```

|dist 檔名|bytes|簽章|SHA-256|
|---|---:|---|---|
|FoodAdditiveGuide-v1.0.0-debug.apk|13,674,786|SDK Debug v2|22d3fe3680b0a7e4edd36f2ce383507fe640cbfad45b1bb6befc6d691fe2ac1d|
|FoodAdditiveGuide-v1.0.0-release-unsigned.apk|1,774,749|未簽，無法直接安裝|630144673eb1b2e231deec275e330a3c92bbc2c466bf536bec740245e2772f73|

- Debug 憑證 SHA-256 為 91d2633d2bf31c702e7d7e247f515d1c0a1697d07ec6eb28deda8b1b6a4c3646。Debug DB 1,155,072 bytes，tw-index-f4f70b0a，SHA-256 為 22980db9bf64c3a004f58a48c3ae79a518f022ceff5d05376ba30b952fb41ce9。僅供比對使用者上傳的名稱及分類。詳見 upload-report.md。
- Release 開啟 R8，仍是 unavailable-1 空結構，DB SHA-256 為 dabda5f1e74a65d25e225b5ac3cbda4ab35d00ee3e648944cdcc544c95b39a30。未簽版不含待審索引。R8 僅另在本機以 Debug 憑證簽署測試副本，SHA-256 為 c9a17e94730506f6bc97c6985ad5c0b5a7ea01134400fef0d4c7fe050ac7992b，該副本未交付。
- 兩個 APK 內的 manifest.json 與 catalog.db 逐一比對相應 source set，zipalign、ELF 16 KB、CRC、金鑰及 fixture 檢查通過。僅 MainActivity 公開，沒有 android.permission.*。網路查證交由外部瀏覽器。Debug 飛航全新安裝、覆蓋安裝及 R8 本機測試副本啟動成功，裝置詳見 test-report.md。正式版未簽署與發布，尚未取得授權及審核結論。

## 前次空庫測試紀錄（歷史）

2026-12-28，工作區 /workspace/Food-Additives，起點為 GitHub dadasx/Food-Additives main 的 262b1a8568f4fa29c9291eed7f40e8b6c27f231b。使用者提供 AGENTS.md 及 docs/Food_Additive_Guide_Android_Spec_v1.0.md，逐一比對與附件相同。變更未 commit、未 push、未發布。狀態為工程版 PARTIAL，資料發布閘 BLOCKED。

## 建置組合

- com.foodadditiveguide.app，versionName 1.0.0，versionCode 10000，minSdk 26、compile/target 36。
- Gradle 8.13、AGP 8.13.2、Temurin JDK 17、Kotlin 與 Compose compiler 2.3.10、KSP 2.3.3、Compose BOM 2025.12.00、Room 2.8.4。其餘鎖定見 gradle/libs.versions.toml、app/gradle.lockfile、gradle/verification-metadata.xml。
- 在專案根目錄啟用本機環境後，以下最終命令 exit 0，158 tasks，71 executed，87 up-to-date，耗時 2m31s。已使用先前下載的依賴，無關閉套件校驗。

```bash
source /workspace/android/activate
./gradlew :app:assembleDebugAndroidTest :app:assembleDebug :app:testDebugUnitTest :app:lintDebug :app:assembleRelease :app:testReleaseUnitTest :app:lintRelease --offline --continue --console=plain
python3 tools/check_apk.py app/build/outputs/apk/debug/app-debug.apk
python3 tools/check_apk.py --unsigned app/build/outputs/apk/release/app-release-unsigned.apk
```

## 產物

|dist 內檔名|大小（bytes）|性質|SHA-256|
|---|---:|---|---|
|FoodAdditiveGuide-v1.0.0-debug.apk|13,475,558|SDK Debug 簽章，APK v2|3e3c9ed1de09dca604e752159251146bd739bfa2a1c42661f2c69265920f69f5|
|FoodAdditiveGuide-v1.0.0-release-unsigned.apk|1,766,721|R8 及資源縮減，未簽，不可直接安裝|61251cff904fcc134e0ade182c93d4701b92f5bb3b10046c27b7fe4ed35753ed|

Debug 憑證 SHA-256 為 91d2633d2bf31c702e7d7e247f515d1c0a1697d07ec6eb28deda8b1b6a4c3646。未取得正式簽章，無正式身分或上架操作。僅為模擬器測試，另以同一 SDK Debug 憑證經 apksigner 簽署 R8 副本，摘要 d563c346b61915da056f22af8187694cfca66a0f2df03968c8665e4c93587f1e。此副本不對外交付。APK 內未封裝 keystore。

tools/check_apk.py 兩次 exit 0。以 aapt、apkanalyzer、apksigner、zipalign、ZIP CRC 和 ELF 檢查。僅主 Activity 對外開放，未要求任何 android.permission.*，僅 AndroidX 自有 DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION。禁止明文流量、停用備份。兩個 APK 包含相同資料庫，無測試資料列及 fixture 檔名。兩個 64-bit ABI 的原生程式庫 LOAD 均為 16384 對齊。

## 資料與驗收

DB 253,952 bytes，schema 1、content unavailable-1、index 1。SHA-256 為 dabda5f1e74a65d25e225b5ac3cbda4ab35d00ee3e648944cdcc544c95b39a30。未下載 9640 與附表，0 筆已審核內容。無可查證的法規條件、健康主張、ADI、別名或識別碼對照，無官方資料授權結論。非資料完整的 V1.0。請見 [測試結果](test-report.md)、[驗收矩陣](acceptance.md) 與 [效能](performance.md)。

## 雲端重用

已將安裝腳本、啟動步驟及受限網路的 20 個官方網域存為草稿，未發布或驗證新環境還原。安裝腳本處理工具鏈，不能代替原始碼交付。GitHub main 仍指向初始版本。保留來源 ZIP 或已備妥工作區後再建立後續環境。命令中的虛擬裝置和 adb 程序不會依賴跨工作階段存活。

安裝結果與裝置紀錄見測試報告。Debug 已確認在 API 26 x86 模擬器安裝及開啟。同版 R8 的本機 Debug 簽署測試副本啟動成功，交付的 release-unsigned 檔案仍為未簽版本。未執行上架或正式簽署。
