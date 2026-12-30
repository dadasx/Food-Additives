# 加了有什麼作用，用在哪裡？

以「玉米糖膠」為例。搜尋卡先告訴讀者它會讓液體更濃稠，幫助配料均勻分散、減少分層。[加拿大衛生部第 4 表 X.1](https://www.canada.ca/en/health-canada/services/food-nutrition/food-safety/food-additives/lists-permitted/4-emulsifying-gelling-stabilizing-thickening-agents.html) 列有乳酪抹醬、沙拉醬與冰淇淋原料，三種配方可能分別利用增稠、乳化或穩定作用。詳情中點「用途出處」可核對資料，台灣法規另列。

搜尋「果膠」，可在粘稠劑和乳化劑兩種分類間看到不同作用。篩選乳化劑時，先呈現沙拉醬的例子。搜尋「聯苯」則顯示用在水果的外包紙上。用途可能發生在生產線、包裝或最終配方。

## 來源與範圍

[食藥署資料集](https://data.gov.tw/dataset/9640)共 804 筆，18 類，730 組中英文名稱。每一列有一組作用及場景，其中 68 組名稱有多個分類。以下合計按記錄列計算。這些材料未提供市場用量、產品出現頻率或銷售統計，無法判定哪種食品最常使用某一添加物。

|畫面標示|筆數|如何閱讀|
|---|---:|---|
|台灣列舉|413|從 CSV 的使用食品範圍與限制擷取例子。保留加工環節、包材和特殊食品形態等區別。省略的限量及條件須查現行原文。|
|加拿大例子|49|依加拿大衛生部食品添加物清單的品項、用途和食品欄位整理。|
|美國例子|4|依美國聯邦法規所載製程或食品整理，僅供理解作用。|
|同類例子|320|官方資料說明該類功能的應用。個別添加物出現於該種食品的情況未經證實。|
|加工環節|18|說明在哪個製程使用，如助濾、消泡、充填或調整酸鹼度。|

- 台灣資料用來識別品名、分類、營養素和食品範圍。正式法規仍須確認適用日期與全部條件。名稱比對含 20 筆候選，附表一範圍或限制有 121 筆文字差異，保留原有提示。用途不隨法規比較日期切換。2025-05-07 修正的 50 個編號沿用按日期對照的獨立區塊。
- [FDA 食品成分用途表](https://www.fda.gov/food/food-additives-and-gras-ingredients-information-consumers/types-food-ingredients)提供功能分類及同類例子。[美國聯邦法規](https://www.govinfo.gov/content/pkg/CFR-2025-title21-vol3/xml/CFR-2025-title21-vol3.xml)、[加拿大衛生部](https://www.canada.ca/en/health-canada/services/food-nutrition/food-safety/food-additives/lists-permitted.html)、[EFSA](https://pmc.ncbi.nlm.nih.gov/articles/PMC7416752/)補充個別用途。外國法規只供技術參考，未推定台灣准用狀態。白陶土與皂土的澄清例子見 [27 CFR 24.246](https://www.govinfo.gov/content/pkg/CFR-2025-title27-vol1/xml/CFR-2025-title27-vol1.xml)。
- 35 筆香料的描述另按 [PubChem 的 Odor 欄位](../data/curated/use-odors.json)整理原料氣味。成品風味會隨濃度及其他配料改變。沒有氣味依據的香料只說明調香作用。同一功能的例子可能重複。
- 僅為待審的食品技術用途說明，無健康評分、攝取量或個人建議。資料來源按[清冊](../data/curated/use-sources.json)留存 URL、查閱時間和雜湊。僅整理事實及原文位置，未散布外部原文。[台灣資料顯名及核對](tw-od-license.md)。補充來源再利用與正式內容仍需審核。
- [逐類規則](../data/curated/use-guide.psv)使用附表候選編號定位已鎖定的 CSV，並以原始紀錄摘要對帳。第八類另依營養素計算基準和食品形態整理。以 L-5-甲基四氫葉酸鈣為例，營養素是葉酸。不得依名稱最後一個字推斷。檢查結果見[涵蓋報告](../data/reports/use-guide.json)。
