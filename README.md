# 食品添加物指南 · Food Additive Guide

離線查詢每種添加物的作用與使用例子、按分類瀏覽，並依產品日期查閱台灣食品添加物修正條文。適用 Android 8.0 以上。

**[下載 Android 預發布版 APK（1.0.0-rc.1）](https://raw.githubusercontent.com/dadasx/Food-Additives/downloads-v1.0.0-rc.1/FoodAdditiveGuide-v1.0.0-rc.1-debug.apk)**　·　[預發布說明](https://github.com/dadasx/Food-Additives/releases/tag/v1.0.0-rc.1)　·　[SHA-256 校驗檔](https://raw.githubusercontent.com/dadasx/Food-Additives/downloads-v1.0.0-rc.1/SHA256SUMS.txt)　·　[測試報告](docs/test-report.md)

本版供安裝測試，使用與 preview.2 相同的 Android SDK Debug 憑證，可直接更新同簽章舊版。APK 放在[版本下載分支](https://github.com/dadasx/Food-Additives/tree/downloads-v1.0.0-rc.1)。手機請點上方 APK 連結，GitHub 的 Source code 壓縮檔供開發使用。

**候選版 1.0.0-rc.1（10003）** 已收錄 804 筆用途、台灣附表一原文和 73 組名稱的 EFSA 評估摘錄。試搜「黃原膠」「沙拉醬」「Ｅ２５０」「INS 471」或「TW 16-002」。搜尋卡會顯示作用及食品或加工例子，詳情可查各項來源和限制。

[資料版本、授權與待驗收項目](docs/edition-rc1.md) · [用途與評估](data/reports/assessments.csv) · [分期施行](data/reports/amendment-dates.csv) · [附表差異](data/reports/annex-review.csv)

<p>
  <img src="docs/screenshots/rc/phone.png" width="23%" alt="手機上的玉米糖膠作用與例子">
  <img src="docs/screenshots/rc/detail.png" width="23%" alt="用途來源和台灣法規分開閱讀">
  <img src="docs/screenshots/rc/wide.png" width="51%" alt="寬視窗清單和詳情並列">
</p>

## 怎麼查修正前後的規定

1. 在首頁點「法規修正」，瀏覽 50 個附表一編號，或只看含尚未生效規定的項目。也可以直接搜尋「棕櫚蠟」或「檸檬酸鎂」。
2. 預設以台灣今天為準。點「選擇適用日期」，國產品選製造日，進口品選進口日。所選日期會沿用至其他品項，點「回到今天」可重設。
3. 詳情頁依用途分列現行、尚未生效和歷史規定。可展開類別備註，依標示頁碼核對修正規定及對照表。

本版只比較 **2025-05-07** 這次修正。特定水果、兩項早產兒食品規定及香料自該日施行，其餘修正自 **2027-07-01** 施行。請查對[最新公告](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0040084)，特別是查詢未來日期時。

<p>
  <img src="docs/screenshots/changes.png" width="30%" alt="離線法規修正與待生效篩選">
  <img src="docs/screenshots/periods.png" width="30%" alt="棕櫚蠟的現行與尚未生效條文">
  <img src="docs/screenshots/cutover.png" width="30%" alt="依所選日期切換新制及歷史條文">
</p>

## 資料涵蓋與限制

- 從 804 筆資料整理出 730 組中英文名稱和 18 個分類。可以試搜「蔗糖酯」、「磷酸」或「Xanthan Gum」。名稱組數不代表獨立物質數。
- 804 筆附表一中，784 筆品名相符、20 筆有對照說明，407 筆可定位附表二。435 個規格連結只供查證。條文有多重食品限制，沒有完整首度施行歷史的規定保留原文與未知狀態。
- 24 份 EFSA 意見按文件日期摘錄。其餘 657 組沒有該批評估，缺值不視為零。群組 ADI 不能按每種鹽類重複計算。未完成獨立專業複核，不能據以判定特定產品的合法性或個人風險。
- Debug 及 R8 讀取相同正式結構的候選目錄。先前的 preview.3 快照僅供回歸和對照，未封裝進 App。歷史報告仍保留各版當時的驗收結果。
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
python3 tools/catalog/export_uses.py
python3 tools/catalog/export_review.py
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
- app/src/main/java/com/foodadditiveguide/app/ 下的 domain 負責查詢解析與法規日期，data 負責 Room、種子、交易更新與 FTS。GuideViewModel 處理防抖與狀態，Guide、Information 和 AmendmentPanels 提供畫面。
- [資料工具](tools/catalog/README.md)、[涵蓋率](data/reports/coverage.json)、[資料檢查](data/reports/validation.json)。原始快照不入版控。所有測試字串位於測試程式，不進正式資料庫。
- [進度](docs/progress.md)、[建置報告](docs/build-report.md)、[測試報告](docs/test-report.md)、[版本記錄](CHANGELOG.md)。

程式授權見 [Apache License 2.0](LICENSE)。資料及文件依各自權利與再利用條款處理。
