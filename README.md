# 食品添加物指南 · Food Additive Guide

繁體中文 Android 查詢工具。可離線搜尋中英文品名、按分類瀏覽，並從品項詳情查看來源與附表頁碼。需要查證時，可選擇以系統瀏覽器開啟官方網站。

**[下載 Android 測試版 APK](https://raw.githubusercontent.com/dadasx/Food-Additives/downloads-v1.0.0-preview.1/FoodAdditiveGuide-v1.0.0-debug.apk)**　·　[預發布說明與 SHA-256 校驗檔](https://github.com/dadasx/Food-Additives/releases/tag/v1.0.0-preview.1)　·　[驗收報告](docs/test-report.md)

支援 Android 8.0 以上。這是以 SDK Debug 憑證簽署的測試版，僅供試用。正式版仍在進行資料審核。

<p>
  <img src="docs/screenshots/first-home.png" width="30%" alt="離線索引首頁，顯示 730 組名稱">
  <img src="docs/screenshots/query.png" width="30%" alt="以 Sucrose Fatty 找到脂肪酸蔗糖酯">
  <img src="docs/screenshots/locator.png" width="30%" alt="顯示附表一第 16 類、編號 002 和第 131 頁">
</p>

## 資料涵蓋與限制

- 從 804 筆資料整理出 730 組中英文名稱和 18 個分類。可以試搜「蔗糖酯」、「磷酸」或「Xanthan Gum」。名稱組數不代表獨立物質數。
- 已將 53 筆資料與附表一第 15～17 類交叉比對。法規版本、生效日、健康證據、ADI、別名和國際編碼仍待查證。請勿據此判斷食品是否准用、安全或適合個人攝取。
- 原始 CSV、PDF 及法規全文未隨版發布。Debug 僅提供待審的名稱、分類和來源索引。規格連結依 CSV 欄位整理，尚未確認連線狀態與版本。詳見[附件核對報告](docs/upload-report.md)。
- App 無帳號、廣告或相機權限，未宣告 INTERNET 權限。搜尋內容留在裝置上。只有主動開啟外部連結才會透過瀏覽器連線。

## 重建

須 JDK 17、Android SDK Platform 36、Build Tools 35.0.0、Platform Tools、Python 3（含 SQLite FTS4）。安裝版本與相容性見 [工具鏈](docs/toolchain.md)。首次取得依賴需可連線至 Gradle 發行站、Google Maven 及 Maven Central。Windows 使用 gradlew.bat。

在目前雲端機器先執行以下兩行。其他機器在專案根目錄設定 JAVA_HOME、ANDROID_HOME、PATH 即可。

```bash
cd /workspace/Food-Additives
source /workspace/android/activate
```

```bash
./gradlew --version
./gradlew :app:assembleDebug :app:testDebugUnitTest :app:lintDebug :app:assembleDebugAndroidTest
python3 -m unittest discover -s tools/catalog -v
python3 tools/check_apk.py app/build/outputs/apk/debug/app-debug.apk
adb devices
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb shell am start -W -n com.foodadditiveguide.app/.MainActivity
```

只在專用測試機執行連線測試，Gradle 會管理安裝與卸載。驗收首次安裝使用全新的虛擬裝置，啟動飛航模式後才安裝。儀器測試包含實際安裝變體的資料非空斷言。Debug 使用附件索引，正式內容另由資料閘獨立驗收。不可為了升級直接卸載使用者既有版本。

```bash
./gradlew :app:connectedDebugAndroidTest
./gradlew :app:assembleRelease :app:testReleaseUnitTest :app:lintRelease
python3 tools/check_apk.py --unsigned app/build/outputs/apk/release/app-release-unsigned.apk
```

Debug 使用本機 SDK 產生的測試憑證，不同電腦產物未必可直接相互覆蓋。release 開啟 R8 與資源縮減，未提供正式金鑰，未簽 APK 不可安裝。沒有自動上傳或發布。

## 程式與資料

- [規格](docs/Food_Additive_Guide_Android_Spec_v1.0.md)、[開發規則](AGENTS.md)、[架構決策](docs/decisions.md)。
- app/src/main/java/com/foodadditiveguide/app/ 下的 domain 負責查詢解析與法規日期，data 負責 Room、種子、交易更新與 FTS。GuideViewModel 處理防抖與狀態，Guide 和 Information 提供畫面。
- [資料工具](tools/catalog/README.md)、[涵蓋率](data/reports/coverage.json)、[資料檢查](data/reports/validation.json)。原始快照不入版控。所有測試字串位於測試程式，不進正式資料庫。
- [進度](docs/progress.md)、[建置報告](docs/build-report.md)、[測試報告](docs/test-report.md)、[版本記錄](CHANGELOG.md)。

程式授權見 [Apache License 2.0](LICENSE)。資料及文件依各自權利與再利用條款處理。
