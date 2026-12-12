# 查出沒有明細的主檔

適用「哪些商品尚無銷售明細」這類網站報表。先確認主檔一列代表什麼、比對用的業務鍵、哪些主檔具備可用編號，以及「沒有」涵蓋的時間和狀態範圍。本次取目前所有銷售明細，回傳有編號的商品，每個商品主檔一列，按主檔 Id 排序。[可直接執行的報表](../../../../examples/sql-reports/products-without-sales.sql)

## 兩種查法為何會差兩列

合成主檔有 A、B、C 三個有效編號。明細若只有兩筆 B，A、C 都該列出。再加入一筆編號為 NULL 的明細，它仍無法對應 A 或 C，業務答案維持兩列。

- `NOT EXISTS` 把每一個商品編號帶進明細查詢。找到相等的明細時排除商品。NULL 與商品編號的比較不成立為真，其他商品仍可逐一判斷。
- `NOT IN (SELECT ProductNo …)` 檢查商品和整份名單。當沒有找到相等的編號，但名單含 NULL 時，結果是 UNKNOWN。WHERE 只保留 TRUE，A、C 因而一起消失。相符明細的重複次數不改變是否存在。
- 主檔編號為 NULL、空字串或全為一般半形空格時，先排除該主檔。比對有效編號時依資料庫原欄位的等號與定序，其他空白字元、大小寫或跨租戶等規則要依當案另定。若各租戶可用相同商品編號，關聯條件也必須包含租戶鍵。

Microsoft 的文件分別定義 NULL 對 IN 的影響及 EXISTS 的存在性判斷。[IN 與 NOT IN](https://learn.microsoft.com/en-us/sql/t-sql/language-elements/in-transact-sql) · [EXISTS](https://learn.microsoft.com/en-us/sql/t-sql/language-elements/exists-transact-sql)

## 執行與驗收

在儲存庫根目錄，沿用[前章指引](sql-server-demo-bootstrap.md)所設的練習實例 `$server`。先唯讀查範例庫，再為合成驗收另外建立一個全新命名的空庫。工具在每個案例的交易中建表、執行同一份報表、回滾並確認測試物件已消失。若已有本輪專用空庫，可將其名稱指定給 `$scratchDatabase`。

```powershell
sqlcmd -S $server -E -d sqldemo -b -i examples/sql-reports/products-without-sales.sql
$scratchDatabase = 'RSB312_' + [guid]::NewGuid().ToString('N').Substring(0, 10)
sqlcmd -S $server -E -d master -b -Q "CREATE DATABASE [$scratchDatabase];"
if ($LASTEXITCODE -ne 0) { throw '無法建立專用的空白測試庫' }
python -m src.sql_missing_sales_check --server $server --empty-database $scratchDatabase
```

驗兩條查法時保留同樣的主檔條件、相同的明細及排序，先寫下預期 Id，再看實際輸出。至少檢查空明細、正常配對、重複與僅多一筆 NULL 的情境。相同總數仍可能列錯商品，應比對逐列 Id 和編號。[合成驗收與對照查詢](../../../../src/sql_missing_sales_check.py) · [獨立 QA 與本章限制](../../../../docs/training/任務書/sql-language-semantics.md)
