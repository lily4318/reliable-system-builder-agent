# SQL 3.1.2 結構化查詢語言

2026-12-07 完成。開發者交付一份「沒有銷售明細的已編碼商品」報表，獨立 QA 在另一個 SQL Server 實例用自己的資料驗收。本章達 L3，證據涵蓋查詢實作、正常結果與邊界行為。[報表 SQL](../../../examples/sql-reports/products-without-sales.sql) · [完整量測](../reviews/2026-12-07-sql-report-evidence.json)

## 教材、歷史與方言

已讀原文、五張圖與共用嵌入。圖 1 說明標準化及應用，圖 2 比較方言，圖 3 說明 ANSI 的工作，圖 4 是歷史時間軸，圖 5 分結構、資料、權限與交易。共用嵌入為版面樣式。明細為 NULL 時如何正確列出商品，是本輪另設的工程應用題。既有 SQLite 練習涵蓋部分集合與更新語意，本輪以 SQL Server 直接驗證報表答案。[教材原件](https://hackmd.io/@johnsonnote/sqlds_sql) · [前章可重建資料庫](sql-demo-db.md)

- 1970 年 Codd 的論文說明資料表示與實體組織的分離。1974 年 Chamberlin、Boyce 發表 SEQUEL。課文所列的商用里程碑中，Oracle 的文件記載 V2 於 1979 年推出，IBM 的歷史記錄把 DB2 最初出貨定在 1983 年。[Codd 原論文](https://research.ibm.com/publications/a-relational-model-of-data-for-large-shared-data-banks) · [SEQUEL 論文](https://research.ibm.com/publications/sequel-a-struciured-english-query-language) · [Oracle 歷史](https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/introduction-to-oracle-database.html) · [IBM 歷史](https://www.ibm.com/history/relational-database)
- NIST 的 FIPS 127 記載採用 ANSI X3.135-1986。ISO 目錄可核對 1987 SQL 標準、1989 完整性增強、2023 Foundation 與另列的屬性圖查詢。這些年份可用原件追溯。僅憑時間軸無法推定某個引擎版本支援整版標準。[ANSI 採用紀錄](https://nvlpubs.nist.gov/nistpubs/Legacy/FIPS/fipspub127-1987.pdf) · [ISO 1987](https://www.iso.org/standard/16661.html) · [ISO 1989](https://www.iso.org/standard/16662.html) · [SQL Foundation](https://www.iso.org/standard/76584.html) · [SQL/PGQ](https://www.iso.org/standard/79473.html)
- 本報表只需 SELECT。合成驗收才用 DDL 建表、DML 裝入資料及交易回滾。用同一組數字 7、2 排序取首筆，SQL Server 2019 的 `TOP (1)` 和 SQLite 3.53.1 的 `LIMIT 1` 都回傳 2。語法差異與排序條件各有原廠文件可核。這次的執行範圍限上述兩個引擎。[SQL Server TOP](https://learn.microsoft.com/en-us/sql/t-sql/queries/top-transact-sql) · [SQLite SELECT](https://sqlite.org/lang_select.html)

## 先預測再查詢

輸出按主檔 Id 排序，每列交 Id、原商品編號。主檔編號為 NULL、空字串或全為一般空格時排除。明細以文字商品編號關聯，金額、數量與明細自己的 Id 不參與配對。本輪採現有資料庫定序與全部明細。

先從 3.1.1 的教材輸入獨立推算，10 個有效商品編號全在 40 筆銷售明細中出現，明細有 10 個相異編號，零筆空編號。預期兩種查法都回零列，原生 SQL Server 的實際結果相符。用 `Id` 排序計算 31 張表的內容指紋，前後一致，另開連線也讀回 31 個主鍵與 471 筆。

下表是開發者在合成庫執行前寫下的預期 Id。實際查詢逐列比對 Id、編號與順序，六組全部相符。A、B、C 分別為 11、22、33，測資另含三筆無有效編號的主檔。

| 明細情境 | 報表使用 NOT EXISTS | 對照使用 NOT IN |
| --- | --- | --- |
| 空明細 | 11、22、33 | 11、22、33 |
| 一筆 B | 11、33 | 11、33 |
| 兩筆 B，加一個找不到主檔的編號 | 11、33 | 11、33 |
| 在上一列只加一筆 NULL 明細 | 11、33 | 零列 |
| 唯一明細是 NULL | 11、22、33 | 零列 |
| A、B、C 都有明細，另有 NULL | 零列 | 零列 |

一筆含 NULL 的明細無法與任何有效編號比對為真。相關子查詢逐個商品判斷有無相等的明細，能保留真正未售的商品。相同情況下，裸 `NOT IN` 對未配對商品得到 UNKNOWN，WHERE 就會移除該列。兩種查法在原範例資料得到同樣答案，只有刻意改一個條件才辨別得出。[可複用的工程指引](../../../.agents/skills/implement-feature/references/sql-unmatched-rows.md) · [六組 SQL Server 驗收](../../../src/sql_missing_sales_check.py)

## 獨立 QA 與範圍

QA 在收到實作前凍結七組合成資料及預期，以另一個 SQL Server 2019 LocalDB 實例、七個新 sqlcmd 程序直接執行同一查詢檔。每次查詢時資料庫均為 READ_ONLY，逐案比對資料前後一致，七組都通過。只多一筆 NULL 時仍列兩筆。另一題刻意讓商品主鍵與明細主鍵數字相碰，驗出正確結果是 Id 4 的文字編號 `0007`。若錯用兩表的 Id 比對，會列出 Id 9 的 `7`。這批已公開的題目也用作後續回歸。[事前凍結的測資](../../../examples/sql-reports/missing-sales-qa-cases.json) · [SQLite 回歸](../../../tests/test_sql_missing_sales.py)

本章就可重現的 SQL 語意記 L3。原庫樣本只有 10 個商品，無法據此估算正式站流量下的查詢速度。實際網站若要依租戶、日期或訂單狀態判斷，需先取得該案的業務範圍與連接鍵。

## 估時與交接

12 月 7 日 20:35（臺北）開工。前章資料庫經唯讀查核可用，開發及獨立 QA 各有可用的 SQL Server 環境。開工時分估製作 8–12 分、修正預留 3–6 分、QA 5–8 分、遠端檢查另約 5–8 分，部分可並行。20:41 完成開發庫六組原生比對，20:44 完成獨立七組覆驗。首次做全庫指紋時，四張空表的序列化結果需統一成空陣列，修正查核工具後重驗通過。12 月 8 日接續寫回訓練分支，整輪交接跨日。PM 估交件時要另外計入等候接續與遠端驗收的時間。逐案執行時間見量測紀錄，持續整合耗時以本次提交的 GitHub 工作流程為準。

下一題依原教材順序進入 [SQL 3.2.1 Insert 語法](sql-insert.md)，由開發者主責、QA 覆驗，涉及鍵值時由架構師協作。[同版訓練主檔](../../AGENT_CAPABILITY_TRAINING.md#目前工作)
