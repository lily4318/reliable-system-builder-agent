# 在 SQL Server 重建並核對教學資料庫

本技能用於 SQL 3.1.1 的專用練習庫。架構或資料腳本都會清除同名舊內容，先把教學用的執行個體、實際連線資料庫及教材版本三者對上，再載入。空庫建結構，結構齊備再載資料。結構與資料在同一交易中提交，最後另開連線讀回。[原課文](https://hackmd.io/@johnsonnote/sqlds_demo_db) · [建置與查核工具](../../../../src/sql_demo_db.py)

## 從空白重做

以下 PowerShell 指令在儲存庫根目錄執行，需 Windows 整合驗證、SQL Server 2019 LocalDB、ODBC 版 `sqlcmd` 與 Python。每次另外建一個具唯一名稱的練習實例和檔案目錄，開發與 QA 可各自重做。若已有授權的專用空庫，可從取得教材那一步開始。

```powershell
$lab = 'RSB311_' + [guid]::NewGuid().ToString('N').Substring(0, 10)
$folder = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) $lab) -ErrorAction Stop
$server = "(localdb)\$lab"
SqlLocalDB create $lab 15.0 -s
if ($LASTEXITCODE -ne 0) { throw '測試實例無法啟動' }
$dbFolder = $folder.FullName.Replace("'", "''")
sqlcmd -S $server -E -d master -b -Q "CREATE DATABASE [sqldemo] ON PRIMARY (NAME=N'sqldemo', FILENAME=N'$dbFolder\sqldemo.mdf') LOG ON (NAME=N'sqldemo_log', FILENAME=N'$dbFolder\sqldemo.ldf');"
if ($LASTEXITCODE -ne 0) { throw '無法建立空資料庫' }
```

下載課文直接連結的兩份 Markdown 原件。工具以 SHA-256 核對版本，可接受 UTF-8 BOM 或 Windows 換行。來源若已更新，開發先查新版差異與逐表預期，再更新指紋與驗收。

```powershell
$schema = Join-Path $folder.FullName 'table.md'
$data = Join-Path $folder.FullName 'data.md'
Invoke-WebRequest 'https://hackmd.io/@johnsonnote/SQLDemoTable/download' -OutFile $schema -ErrorAction Stop
Invoke-WebRequest 'https://hackmd.io/@johnsonnote/SQLDemoData/download' -OutFile $data -ErrorAction Stop
python -m src.sql_demo_db init --server $server --database sqldemo --schema $schema --data $data
if ($LASTEXITCODE -ne 0) { throw '先查錯誤與庫中現況' }
python -m src.sql_demo_db verify --server $server --database sqldemo
```

兩次成功都會得到 `SQL311 tables=31 populated=27 rows=471 primary_keys=31`。核對的是 31 張指定表各自的筆數、表總數及主鍵總數。把引擎版本、測試時間、摘要與未驗範圍交給下一位。課程練習要接續使用時保留自己的專用實例與資料檔。

## 看懂拒絕與恢復

| 觀察 | 工程判讀與下一步 |
| --- | --- |
| SQL 51001 | 目前連線的庫名不同。檢查伺服器與連線實際選取的庫。兩處原圖及查詢下拉選單指向 `sqldemo`。 |
| SQL 51002、51003 | 同庫有初始化工作，或帳號無法完整看見物件。等當前工作完成後讀回，或改在能核實空庫的授權練習環境執行。 |
| SQL 51004 | 目標已有使用者物件。以前次產物為準先執行 `verify`。要測全新建置就另開空庫。 |
| 途中失敗或沒有成功回執 | 由新連線確認實際狀態。每個 `GO` 是客戶端送出一個批次，整輪持續使用同一連線與交易。工具用 `sqlcmd -i` 的 UTF-8 批次檔送入完整教材，同時檢查程序狀態與提交後的回執。 |

初次開發時，這套 Windows 用戶端從標準輸入收到完整批次後曾回傳成功，另開連線卻查到零張表。實測的舊行為、修正及驗收界線保存在[本章任務書](../../../../docs/training/任務書/sql-demo-db.md)。[Microsoft 的 sqlcmd 選項](https://learn.microsoft.com/en-us/sql/tools/sqlcmd/sqlcmd-utility) · [交易錯誤處理](https://learn.microsoft.com/en-us/sql/t-sql/statements/set-xact-abort-transact-sql)
