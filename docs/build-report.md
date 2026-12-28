# Food Additive Guide 1.0.0 建置報告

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
