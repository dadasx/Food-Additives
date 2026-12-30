# 食品添加物指南｜介面設計規範

使用者常在看食品包裝時以手機查詢。第一眼應能認出名稱、知道添加後改變了什麼，並找到食品或製程例子。需要確認條件的人可以再查條文、施行日及原始出處。預覽資料必須看得出可信範圍。

## 設計決策與官方依據

採用 **Material Design 3** 原生 Android 元件及清單與詳情版型。既有 Kotlin、Jetpack Compose、Navigation 與 MaterialTheme 可以共用語意、焦點、文字縮放和淺深色。六個指定頁面的取捨如下，其他平台的長度值只供比較。

|官方指南|讀到的規則|在本專案的用法|
|---|---|---|
|[Apple HIG Layout](https://developer.apple.com/design/human-interface-guidelines/layout)|重要內容靠閱讀起點，群組對齊，以留白和漸進揭露降低負擔。依可用空間與安全區重排，字級調大時堆疊。|先說作用與場景，長法條放下方。尊重系統列、鍵盤和字級，不移植 Apple 平台材質與 pt 尺寸。|
|[Google M3 Canonical layout examples](https://m3.material.io/foundations/layout/canonical-examples/overview)|動態卡片流適合探索，清單與詳情適合父子資料，輔助窗格適合上下文。選取狀態跨視窗保留。|採清單與詳情。單欄返回結果，雙欄凸顯選取項，未選時提供閱讀提示。另見 [Breakpoints](https://m3.material.io/foundations/layout/breakpoints) 和 [Grids and spacing](https://m3.material.io/foundations/layout/grids-spacing)。|
|[Microsoft Fluent 2 Layout](https://fluent2.microsoft.design/layout)|4 單位為主，圖示有光學修正，文字對齊起點、圖示置中。欄、欄溝、邊界分工，重排優先。|採 4 dp 基準，觸控區至少 48 dp，不疊加 Fluent 的六段網頁斷點。|
|[IBM Carbon Spacing](https://carbondesignsystem.com/building-blocks/foundations/spacing/overview)|2、4、8 倍數的 13 階刻度涵蓋 2 到 160 px。父容器負責間距，斷點切換既有刻度。|由 Page、Panel 與排列容器控制間距，密集區之間留出呼吸空間。|
|[Atlassian Spacing](https://atlassian.design/foundations/spacing/)|基準 8 px，0–8 用於緊密關係，12–24 用於群組，32–80 用於版面。相同語意維持相同節奏。|共用語意 token，項目之間、群組內部和頁邊有明確區別。|
|[Ant Design Layout](https://ant.design/docs/spec/layout/)|8 單位基準，24 欄示例固定欄溝、欄寬伸縮，事先界定伸縮區域。|寬窗固定清單，詳情彈性延展。長文限寬，避免把後台 24 欄套到手機。|

## 單一設計來源

程式值集中在 [DesignTokens.kt](app/src/main/java/com/foodadditiveguide/app/DesignTokens.kt)。只用 GuideTokens、MaterialTheme、Material 3 預設尺寸。禁止在頁面新增裸 dp、sp、色碼、圓角、字號、行高、任意尺寸或負間距。新需求先說明用途、同步本表、共用元件和測試，再改頁面。

|角色|值及規則|
|---|---|
|間距|tight 4 dp 給同一標題與說明，related 8 給同組欄位，gap 12 給相鄰卡片，inset 16 給卡片內距和窄窗頁邊，roomy 24 給寬窗頁邊、欄溝和頁尾。禁止子項重複加父層留白。|
|形狀與尺寸|卡片與搜尋框 16 dp，應用標誌 40 dp、圓角 12 dp，進度圖示 24 dp，最小點擊區 48 × 48 dp。文字容器可增高。|
|字級與行高（sp）|Material 3 headlineSmall 24/32 頁名，titleLarge 20/28 品名及區塊，titleMedium 16/24 小標，bodyLarge 16/24 作用、食品、條文，bodyMedium 14/20 次要資訊，bodySmall 12/16 註記，labelLarge 14/20 操作和標籤。系統字型與縮放。中文正文不加字距，短摘要和提示使用平衡換行。|
|顏色|使用 GuideTheme 淺色及深色調色盤。surface 放正文，background 分區，primary 強調標籤及操作，primaryContainer 搭 onPrimaryContainer 標選取或提示，篩選與主題使用同色的 secondaryContainer 搭 onSecondaryContainer，onSurfaceVariant 放次要文字。一般文字對比目標至少 4.5 比 1。狀態須有文字。|

## 視窗、對齊與資訊層級

以 WindowInsets.safeDrawing 內可用寬度為準，使用 start/end 與 dp。長文單欄上限 760 dp，雙欄外框上限 1200 dp，超出置中。窗格標題與主要控制項對齊頁邊，卡片內文對齊同一起點。篩選項空間不足時換行或允許水平捲動。小高度視窗必須能垂直捲動到所有主要操作。文字不可裁切、疊印、靠縮小字級或省略條件達成排版。

|寬度 dp|清單與詳情|頁邊 / 欄溝 dp|
|---|---|---|
|小於 600|單欄滿寬，切頁|16 / 無|
|600–839|單欄限寬，切頁|24 / 無|
|840–1199|清單 360 dp，詳情填滿餘寬|24 / 24|
|1200–1599|清單 412 dp，詳情彈性|24 / 24|
|1600 以上|維持雙欄及外框上限|24 / 24|

- 搜尋卡先呈現中文名、英文辨識、作用和場景。分類篩選決定優先作用。同一物質的其他用途在詳情完整列出。雙欄可直接切換，保留查詢和清單位置。
- 台灣列舉、國外同類舉例與加工環節分開標示。例子沒有市場頻率意義。作用描述食品變化，禁止推論疾病或個人安全。分期條文、健康證據與 ADI 各自成區，保留未知與可追溯定位。
- 系統列與輸入法避讓只處理一次。圖示的功能以可朗讀文字說明，裝飾圖示無描述，章節加 heading。長中英名稱、無結果、錯誤和載入狀態都要可讀。

## 每次頁面變更的驗證

先讀本檔及 [.agents/skills/guide-ui/SKILL.md](.agents/skills/guide-ui/SKILL.md)，依 Skill 執行 token 檢查、編譯、測試、實際截圖與逐張目視。至少涵蓋窄手機、一般手機、寬窗選取、放大字及深色，記錄視窗、主題、測試路徑、缺陷和改後截圖。對齊起點、留白、層級、觸控、捲動與文字換行逐一確認。修正後重跑相同情境，未渲染不得宣稱通過。不可用示意圖取代 App 畫面。
