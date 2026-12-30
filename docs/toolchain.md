# Android 開發環境

## 1.0.0-rc.1 補充

沿用 Android 36 編譯平台與 35.0.0 建置工具。測試環境 Android Emulator 37.3.10，軟體加速，API 26 default x86。另由 Android SDK 官方清冊取得 Android 17 API 37 default x86_64 revision 6，已核對 [Google 清冊](https://dl.google.com/android/repository/sys-img/android/sys-img2-3.xml) 的檔案大小及摘要。映像僅用於驗收。建庫環境使用 lxml 6.1.1、pdfplumber 0.11.9 及 pdftotext 25.03.0。適用裝置範圍及測試限制詳見 test-report.md。

2026-12-28 在 Debian 13 x86_64、4 CPU 配額、32 GiB 記憶體、約 60 GiB 可用空間上建立。原機只有 Java 21 JRE。雲端另裝 Temurin JDK 17.0.21.1+2，編譯、測試、Gradle 一律 JDK 17。使用者已確認 SDK 授權。專案目錄 /workspace/Food-Additives，先執行 `source /workspace/android/activate`。其他環境設定 JAVA_HOME、ANDROID_HOME 及 PATH 後使用版庫 wrapper。

|項目|選擇與核對|
|---|---|
|Android|SDK Platform 36 r2，min 26，target 36，Build Tools 35.0.0，Platform Tools 37.0.3。採用已發行的 API 36，未宣稱最新。Android 17 另驗。|
|Gradle / AGP|8.13 / 8.13.2，採支援 Kotlin 2.3 的 8.x 分支。Wrapper 由官方發行包產生，distributionSha256Sum 鎖定。|
|Kotlin / Compose compiler / KSP|2.3.10 / 2.3.10 / 2.3.3，使用 Kotlin 同版 Compose plugin、KSP2。|
|Compose BOM / Room|2025.12.00 / 2.8.4，BOM 管理 UI 版本，Room compiler 與 runtime 同版。|
|其餘|見 gradle/libs.versions.toml。Google Maven、Maven Central。|

已查 Google SDK repository2-1.xml、Google Maven AGP/BOM 與 Maven Central KSP 官方發行描述。Wrapper JAR SHA-256 81a82aaea5abcc8ff68b3dfcb58b3c3c429378efd98e7433460610fecd7ae45f 與 services.gradle.org 一致。相容表與發布條件須分別核對，不能以編譯成功代替。

- https://developer.android.com/build/releases/past-releases/agp-8-13-0-release-notes
- https://developer.android.com/build/kotlin-support
- https://kotlinlang.org/docs/gradle-configure-project.html
- https://developer.android.com/develop/ui/compose/bom/bom-mapping
- https://developer.android.com/jetpack/androidx/releases/room
- https://github.com/google/ksp/releases/tag/2.3.3

重建與測試命令見 README.md 及 test-report.md。SDK XML v4 可能觸發 AGP XML v3 reader 警告。沒有 /dev/kvm，adb 初次因 HOME 唯讀失敗，改用工作區獨立 HOME 後可啟動，無裝置連線。

查閱 JetBrains/kotlin-web-site 官方 gradle-configure-project.md（GitHub master）後，將初選 2.3.0 修正為 2.3.10。前者完整支援表至 AGP 8.13.0，後者涵蓋 AGP 8.2.2–9.0.0、Gradle 7.6.3–9.0.0。2.3.10 納入所選 AGP 修訂版。

測試機採用 Android Emulator 37.3.10、AOSP Android 8.0 API 26 x86 r1、Nexus S（480×800，240 dpi），沒有 /dev/kvm。命令列工具 17093898，透過 Android CLI 的 SDK Manager 安裝 stable 套件。雲端可使用下列命令重啟已建立的專用 AVD。硬體加速主機可省略 TCG 選項。僅在此專用裝置改飛航狀態。

```bash
source /workspace/android/activate
export ANDROID_AVD_HOME=/workspace/android/user/avd
ANDROID_I_WANT_MY_TCG=yes "$ANDROID_HOME"/emulator/emulator -avd Guide26 -no-window -no-audio -no-boot-anim -no-snapshot -gpu swiftshader_indirect -accel off -cores 2 -memory 1536 -no-metrics
```

另一個 shell 同樣啟用環境。以 adb devices 確認序號，檢查 adb shell getprop sys.boot_completed 等於 1 後才安裝。軟體模擬需時較長，不能用於中階實體裝置 p95 驗收。

Gradle verification-metadata.xml 鎖住本次 Linux 建置取得的 819 筆 SHA-256。此清單由官方倉庫下載的檔案產生，未逐一查核上游 PGP 簽章。其他作業系統若引入平台專屬 aapt2 等不同檔案，請核實來源及官方摘要後補充校驗，勿關閉驗證。Debug、Release、AndroidTest 相關 classpath 由 app/gradle.lockfile 鎖定。JVM code cache 調整為 512 MiB，減少同一 daemon 多次編譯後的壓力。Robolectric 4.16.1 在 JDK 17 使用 API 35，SDK 36 的 JVM 模擬需 Java 21，未混用。

仍無法直接讀取 developer.android.com 的全部官方矩陣及通路要求。初次建置前已核對可取得的 Maven/SDK metadata，稍後依 JetBrains 官方相容表修正 KGP，編譯與測試只能驗證本次組合。正式發布前須再獨立確認。
