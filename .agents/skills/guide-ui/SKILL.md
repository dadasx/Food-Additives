---
name: guide-ui
description: 建立、修改或檢查食品添加物指南的 Android Jetpack Compose 前端、頁面、導覽、主題、元件及可見文字時使用。先讀 DESIGN.md，再按 Material 3 設計、實機渲染、截圖、修正與複驗。
---

# Guide UI

從專案根目錄操作。每次開始先完整閱讀 AGENTS.md、DESIGN.md 和 DesignTokens.kt，再看受影響的 Compose 頁面、字串與測試。說明主要任務、資料狀態及預計檢查的視窗。修改既有頁時先保留可比較的畫面或現況記錄。

1. 依使用者閱讀順序配置標題、作用、場景、來源及動作。使用 Page、Panel、MaterialTheme 和 GuideTokens。尺寸要新增角色時先更新 DESIGN.md、token 及邊界測試。保留舊版資料、搜尋狀態、未知標記和分期施行資訊。
2. 執行下列命令。腳本會阻擋頁面內的尺寸、色碼等常值，以及兩種主題中 24 組常用文字與底色對比低於 4.5 的變更。它不檢查透明疊色，不能替代渲染。

```sh
python3 .agents/skills/guide-ui/scripts/check.py
./gradlew :app:assembleDebug :app:testDebugUnitTest :app:lintDebug
adb devices
adb -s "$ANDROID_SERIAL" install -r app/build/outputs/apk/debug/app-debug.apk
adb -s "$ANDROID_SERIAL" shell am start -n com.foodadditiveguide.app/.MainActivity
```

3. 使用專用測試模擬器，明確選定 ANDROID_SERIAL。每個改動頁面以實際資料操作到目標狀態，等載入完成及動畫停止，收起鍵盤。執行下列命令擷取當前視窗。腳本不改裝置設定。切換顯示或字型前記下原值，完成還原。不得截取無關畫面及個資。

```sh
python3 .agents/skills/guide-ui/scripts/capture.py search-phone
```

4. 至少驗收 320–360 dp 與一般手機直向、840 dp 以上雙欄、1.3 倍以上字型和深色。可用專用 AVD 的 wm size、wm density、settings put system font_scale。寬度換算為像素乘 160 再除以密度。測 600、840、1200、1600 前後的邏輯、長中英文、空狀態、鍵盤、安全區及返回。共用元件改動需抽查其餘受影響路徑。
5. 用圖像檢視工具逐張開啟 dist/visual 下的 PNG，核對頁邊和內距、分組、首屏重點、換行、遮擋、明暗對比和狀態辨識。用 Compose 測試核對觸控與可達性。發現問題直接修正，重建安裝，保留前後檔並逐張重看，直到通過。將命令、裝置、路徑、結果、修正及證據寫入 docs/test-report.md。無法渲染時記 BLOCKED 和實際原因，另列未跑項目。

## 重複驗證目錄頁面

設定可用像素至少 920 × 820 的測試模擬器，安裝同次建置的主程式與測試 APK。以下命令會在測試宿主載入正式 Compose 元件、真實 Room 與實際資料。每次使用不同輸出目錄。測試只調整宿主內的窗格和字體，請另用 capture.py 確認主程式的系統列與鍵盤。

```sh
./gradlew :app:assembleDebug :app:assembleDebugAndroidTest
adb -s "$ANDROID_SERIAL" install -r app/build/outputs/apk/debug/app-debug.apk
adb -s "$ANDROID_SERIAL" install -r -t app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk
python3 .agents/skills/guide-ui/scripts/matrix.py
```

測試涵蓋 320 × 533、390 × 820、深色兩倍字、920 × 820 雙欄與分類、設定。開啟所有圖片檢查，再針對本次額外改動的頁面補拍。測試失敗先檢視 runner.txt，確認畫面完成後重新驗證。舊圖不能充作本輪結果。
