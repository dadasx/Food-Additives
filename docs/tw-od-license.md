# 食藥署食品添加物資料集授權與顯名

**資料集頁面明列政府資料開放授權條款第 1 版。2026-12-30（台灣）已重新下載官方 CSV，與收到的 61_2.csv 逐位元相同。**

## 顯名聲明

> 1. 衛生福利部食品藥物管理署　《食品添加物使用範圍及限量暨規格標準資料集》（2016 年上架，食藥署 InfoId 61，頁面未列資料版號）
> 2. 此開放資料依政府資料開放授權條款 (Open Government Data License) 進行公眾釋出，使用者於遵守本條款各項規定之前提下，得利用之。
> 3. 政府資料開放授權條款：[https://data.gov.tw/license](https://data.gov.tw/license)

來源為[政府資料開放平臺資料集 9640](https://data.gov.tw/dataset/9640)及[食藥署資料頁](https://data.fda.gov.tw/frontsite/data/DataAction.do?method=doDetail&infoId=61)。App 整理中英文品名、分類及搜尋索引，並另行核對法規附表。資料提供機關未藉授權推薦或核准本 App。

顯名中的 2016 年為上架年。已記錄本次下載日期與檔案摘要，官方未列內容版號。其他法規附件、個別規格文件和國際評估文章各自核對使用依據。

## 依使用者提供的四頁 PDF 核對

| 位置 | 項目 | 讀取結果 |
|---|---|---|
| 第 1 頁 | 名稱及欄位 | 食品添加物使用範圍及限量暨規格標準資料集。CSV 的類別、中文品名、英文品名、使用食品範圍及限量、使用限制、規格、類別說明，與既有檔案順序一致。 |
| 第 1–2 頁 | 下載資源 | [CSV](https://data.fda.gov.tw/opendata/exportDataList.do?method=ExportData&InfoId=61&logType=2)、[JSON](https://data.fda.gov.tw/opendata/exportDataList.do?method=ExportData&InfoId=61&logType=5)、[XML](https://data.fda.gov.tw/opendata/exportDataList.do?method=ExportData&InfoId=61&logType=1)，皆為 UTF-8，均顯示「資料量 0」。 |
| 第 1–2 頁 | 資源品質檢測 | CSV、JSON 為 2026-12-01 09:06:26，XML 為同日 09:06:27。這些是檢測時間，無法據此判定版本。 |
| 第 3 頁 | 提供與授權 | 衛生福利部食品藥物管理署，政府資料開放授權條款第 1 版，免費，不定期更新。 |
| 第 3 頁 | 時間 | 2016-01-01 上架，詮釋資料更新於 2025-11-25 10:07。未列資料內容截止日、版號或法規施行日。 |
| 第 4 頁 | 活化應用 | 屬應用展示，未作為食品安全或健康證據。 |

PDF 顯示的頁址為 about:blank，資料集編號 9640 依既有專案與對話記錄。食藥署 InfoId 61 和資源連結依印出文字轉錄，另有 [API 說明](https://data.fda.gov.tw/opendata/exportDataList.do?method=openDataApi&InfoId=61)。前次遇到 HTTP 403，現已成功開啟官方資料集頁及 CSV，均回應 200。來源及摘要見[資料集核對記錄](../data/curated/tw-od-9640.json)。

## 已有資料與後續核對

- 既有 `61_2.csv` 有 804 筆資料，18 個分類，UTF-8 含 BOM。SHA-256 為 `b40c8354f2c6263a063d1d0262f609f43665c4d8ddbc32c390a3560bc7487249`。頁面顯示的 0 和實檔數量有落差，原因待查。保留本機內容。
- 2026-12-30 03:56（台灣）直接取得官方 CSV，共 875,596 bytes。雜湊與原 CSV 一致。下載日期僅表示查閱時間，官方未載內容版次。App 設定頁加入資料顯名與授權連結。
- 使用者另附的[政府資料開放授權條款第 1 版](https://data.gov.tw/license)訂定於 2015-07-27。第二條允許適用資料用於產品、改作與散布，不含專利或商標。第三條要求尊重著作人格權並明確顯名。未履行顯名義務，依條款視為自始未取得授權。
