# SQL 3.2.1 Insert 語法

由開發者接手，QA 另開連線驗收，涉及欄位與唯一鍵的決定由架構師檢視。先修 [SQL 3.1.2](sql-language-semantics.md) 已在 SQL Server 驗證查詢語意。從[原教材](https://hackmd.io/@johnsonnote/sqlds_sql_insert)與[教材登錄](../curriculum-coverage.json)核對課文、附圖及版本。既有 SQLite 紀錄涵蓋部分 INSERT SELECT 的集合語意，本單元仍待原生驗證。

選一項會影響網站資料寫入的行為，例如建立名單時避免同一來源重複加入。使用專用測試庫與合成資料。先寫預期筆數、唯一鍵及第二次執行的結果，再實作、以新連線核對實際增加的列、原列是否保存及錯誤後狀態。若需指定識別值，分清來源行為、SQL Server 的 IDENTITY 規則及適用範圍，再決定本輪是否需要實測。

PM 根據可用時段及前輪實測分估製作、修復和驗收，免重問已知資料。QA 自行設計重複或失敗的一筆，核對前後資料，將結果回寫當輪任務與[唯一主檔](../../AGENT_CAPABILITY_TRAINING.md#目前工作)。


## RSB-B-001｜候選實作（2026-12-09；未原生執行）
已讀監督交接 5d8b3bf5dc26803960e1baac3d9c4665e64c9e5f、前章原生證據及 src/sql_missing_sales_check.py。前章使用 Windows LocalDB、sqlcmd -E；不能推定本排程可用。原教材矩陣已有正文 hash 但九圖未取，本輪未取得全文，不認列閱讀。採 EP-03 完整業務鍵與交易、EP-05 批次粒度；不把 SQLite 或既有 CI 當 T-SQL 驗收。

以下為合成網站名單新增的可執行 sqlcmd 候選腳本。只允許專用空庫 RSB_SQL321；不建庫、不碰 sqldemo。第一個連線以 -b -V 11 -i 執行，第二連線用下方查詢核對。測試庫由已授權執行者建立及清理。單寫入者練習，並行及未知提交另驗。

```sql
:ON ERROR EXIT
SET NOCOUNT ON;
SET XACT_ABORT ON;
IF DB_NAME() <> N'RSB_SQL321' OR EXISTS
 (SELECT 1 FROM sys.objects WHERE is_ms_shipped = 0)
 THROW 51321, 'Dedicated empty database required', 1;
BEGIN TRAN;
CREATE TABLE dbo.Roster (
  EventId int NOT NULL, SourceId int NOT NULL,
  Label nvarchar(40) NOT NULL CHECK (LEN(Label)>0),
  PRIMARY KEY(EventId, SourceId)
);
INSERT dbo.Roster(EventId,SourceId,Label) VALUES (1,10,N'original'),(2,20,N'other');
CREATE TABLE #Source (EventId int NOT NULL, SourceId int NOT NULL,
 Label nvarchar(40) NOT NULL, PRIMARY KEY(EventId,SourceId));
INSERT #Source VALUES (1,10,N'changed'),(1,20,N'new'),(2,10,N'cross-event');
INSERT dbo.Roster(EventId,SourceId,Label)
 SELECT s.EventId,s.SourceId,s.Label FROM #Source s
 WHERE NOT EXISTS (SELECT 1 FROM dbo.Roster r
 WHERE r.EventId=s.EventId AND r.SourceId=s.SourceId);
IF @@ROWCOUNT <> 2 THROW 51322,'first insert count',1;
INSERT dbo.Roster(EventId,SourceId,Label)
 SELECT s.EventId,s.SourceId,s.Label FROM #Source s
 WHERE NOT EXISTS (SELECT 1 FROM dbo.Roster r
 WHERE r.EventId=s.EventId AND r.SourceId=s.SourceId);
IF @@ROWCOUNT <> 0 THROW 51323,'repeat insert count',1;
COMMIT;
BEGIN TRY
 BEGIN TRAN;
 INSERT dbo.Roster(EventId,SourceId,Label) VALUES (3,30,N'valid'),(3,31,N'');
 COMMIT;
 THROW 51324,'expected constraint failure',1;
END TRY
BEGIN CATCH
 IF XACT_STATE() <> 0 ROLLBACK;
 IF ERROR_NUMBER() <> 547 THROW;
END CATCH;
IF @@TRANCOUNT <> 0 OR EXISTS(SELECT 1 FROM dbo.Roster WHERE EventId=3)
 THROW 51325,'rollback failed',1;
SELECT EventId,SourceId,Label FROM dbo.Roster ORDER BY EventId,SourceId;
GO
```

第二連線唯讀驗收（先核 DB_NAME）：SELECT EventId,SourceId,Label FROM dbo.Roster ORDER BY EventId,SourceId; 預期精確四列 (1,10,original),(1,20,new),(2,10,cross-event),(2,20,other)。核主鍵兩欄及順序（sys.index_columns/sys.indexes），確認 EventId=3 零列。原列不得被 changed 覆寫。負例：來源重複完整鍵應拒絕而非任意取一；此例來源暫存 PK 守門，尚未執行該負例。並行 NOT EXISTS 可能競爭，不能宣稱無錯冪等；需另驗鎖/隔離與唯一鍵衝突處理。IDENTITY_INSERT 不在本切片。

狀態：CANDIDATE_CODE_UNEXECUTED；L0 不變；獨立 QA、原生測試、教材全文、陌生遷移均待驗。下一步：取得原教材及授權 LocalDB 或確認零額外費用的 CI runner，再執行本腳本與第二連線，B 覆驗。若仍受阻，依 TD-005-R2 選其他可獨立訓練切片，不重複空檢測。


## RSB-B-002｜修正版候選（2026-12-09；取代前版執行方式，歷史保留）
SOURCE_SHA: da1a59c49cfd74bb88cf743153c90d34f98f1b87
本輪依 B 的靜態缺陷修正，拆成四個 sqlcmd 檔案；每個以獨立程序執行，指定已授權隔離空庫 RSB_SQL321，使用 -b -V 11 -i，任何非零退出即停止。禁止在正式庫執行。未取得原教材完整內容及原生環境，以下僅候選，非已驗。不要重跑初始化；若結果未知，先唯讀對帳。

### 01-init.sql
```sql
:ON ERROR EXIT
SET XACT_ABORT ON;
IF DB_NAME() <> N'RSB_SQL321' OR EXISTS (SELECT 1 FROM sys.objects WHERE is_ms_shipped=0)
 THROW 51321,'Dedicated empty database required',1;
BEGIN TRAN;
CREATE TABLE dbo.Roster(EventId int NOT NULL, SourceId int NOT NULL,
 Label nvarchar(40) NOT NULL CHECK(LEN(Label)>0), PRIMARY KEY(EventId,SourceId));
INSERT dbo.Roster VALUES(1,10,N'original'),(2,20,N'other');
COMMIT;
GO
```

### 02-import.sql（首次及提交後新程序重跑）
```sql
:ON ERROR EXIT
SET NOCOUNT ON;
SET XACT_ABORT ON;
IF DB_NAME() <> N'RSB_SQL321' THROW 51321,'Wrong database',1;
DECLARE @expected int = $(Expected);
CREATE TABLE #Source(EventId int NOT NULL, SourceId int NOT NULL,
 Label nvarchar(40) NOT NULL, PRIMARY KEY(EventId,SourceId));
INSERT #Source VALUES(1,10,N'changed'),(1,20,N'new'),(2,10,N'cross-event');
BEGIN TRAN;
INSERT dbo.Roster(EventId,SourceId,Label)
 SELECT s.EventId,s.SourceId,s.Label FROM #Source s
 WHERE NOT EXISTS(SELECT 1 FROM dbo.Roster r WHERE r.EventId=s.EventId AND r.SourceId=s.SourceId);
IF @@ROWCOUNT <> @expected THROW 51322,'Unexpected insert count',1;
COMMIT;
IF @@TRANCOUNT <> 0 THROW 51323,'Open transaction',1;
GO
```

### 03-negative.sql
```sql
:ON ERROR EXIT
SET XACT_ABORT ON;
IF DB_NAME() <> N'RSB_SQL321' THROW 51321,'Wrong database',1;
BEGIN TRY
 BEGIN TRAN;
 INSERT dbo.Roster VALUES(3,30,N'valid');
 IF @@ROWCOUNT <> 1 THROW 51324,'First statement failed',1;
 INSERT dbo.Roster VALUES(3,31,N'');
 COMMIT;
 THROW 51325,'Expected CHECK failure',1;
END TRY
BEGIN CATCH
 IF XACT_STATE() <> 0 ROLLBACK;
 IF ERROR_NUMBER() <> 547 THROW;
END CATCH;
IF @@TRANCOUNT <> 0 OR EXISTS(SELECT 1 FROM dbo.Roster WHERE EventId=3)
 THROW 51326,'Rollback failed',1;
CREATE TABLE #Duplicate(EventId int NOT NULL,SourceId int NOT NULL,PRIMARY KEY(EventId,SourceId));
INSERT #Duplicate VALUES(1,10);
BEGIN TRY
 INSERT #Duplicate VALUES(1,10);
 THROW 51327,'Expected duplicate failure',1;
END TRY
BEGIN CATCH
 IF ERROR_NUMBER() NOT IN (2601,2627) THROW;
END CATCH;
IF (SELECT COUNT(*) FROM #Duplicate) <> 1 THROW 51328,'Duplicate guard failed',1;
GO
```

### 04-verify.sql（另開唯讀連線）
```sql
:ON ERROR EXIT
IF DB_NAME() <> N'RSB_SQL321' THROW 51321,'Wrong database',1;
DECLARE @Expected TABLE(EventId int,SourceId int,Label nvarchar(40));
INSERT @Expected VALUES(1,10,N'original'),(1,20,N'new'),(2,10,N'cross-event'),(2,20,N'other');
IF (SELECT COUNT(*) FROM dbo.Roster) <> 4
 OR EXISTS(SELECT EventId,SourceId,Label FROM dbo.Roster EXCEPT SELECT EventId,SourceId,Label FROM @Expected)
 OR EXISTS(SELECT EventId,SourceId,Label FROM @Expected EXCEPT SELECT EventId,SourceId,Label FROM dbo.Roster)
 THROW 51329,'Exact rows differ',1;
DECLARE @Keys TABLE(Ordinal int,ColumnName sysname);
INSERT @Keys SELECT ic.key_ordinal,c.name FROM sys.indexes i
 JOIN sys.index_columns ic ON ic.object_id=i.object_id AND ic.index_id=i.index_id
 JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id
 WHERE i.object_id=OBJECT_ID(N'dbo.Roster') AND i.is_primary_key=1 AND ic.key_ordinal>0;
IF (SELECT COUNT(*) FROM @Keys)<>2
 OR NOT EXISTS(SELECT 1 FROM @Keys WHERE Ordinal=1 AND ColumnName=N'EventId')
 OR NOT EXISTS(SELECT 1 FROM @Keys WHERE Ordinal=2 AND ColumnName=N'SourceId')
 THROW 51330,'Primary key differs',1;
SELECT N'PASS' AS ExactRowsAndKey;
GO
```

### 機器執行順序（PowerShell；已授權 Windows LocalDB 才執行）
```powershell
$server = '(localdb)\MSSQLLocalDB'
function Invoke-Case($file, $expected) {
  $argsSql = @('-S',$server,'-E','-d','RSB_SQL321','-b','-V','11','-i',$file)
  if ($null -ne $expected) { $argsSql += @('-v',"Expected=$expected") }
  & sqlcmd @argsSql
  if ($LASTEXITCODE -ne 0) { throw "Failed: $file ($LASTEXITCODE)" }
}
Invoke-Case '01-init.sql' $null
Invoke-Case '02-import.sql' 2
Invoke-Case '02-import.sql' 0
Invoke-Case '03-negative.sql' $null
Invoke-Case '04-verify.sql' $null
```
每次呼叫新程序；第二次 import 在首次 commit 後執行。負例先成功寫入再獨立 statement 失敗；最後新連線雙向集合與筆數及 PK 順序斷言。來源重複鍵負例獨立於業務表；尚未驗完整匯入入口的拒絕傳遞。單寫入者限定；並行、未知提交、IDENTITY_INSERT、陌生遷移與獨立 QA 仍待驗。L0 不變。下一輪不重寫此候選；先查零額外費用原生環境，若無可用路徑依 TD-005-R2 轉可實測切片。B 保留 issue open，待實測覆驗。


## 2026-12-10｜RSB-B-003 工程診斷執行（非 SQL Server 單元驗收）
SOURCE_SHA: 01b127928918a2cb488e41fc04ce3f89d74fd037
- 依使用者核准重構執行機制，保留 RSB-B-001/002 OPEN、Insert L0；本切片使用既有 EP-03 冪等與完整鍵、EP-05 可核驗快照，不另造 Skill。Node.js v22.16.0、node:sqlite 3.49.1（experimental）；合成檔案庫，無外部服務、真資料或額外依賴。先查 PR 變更清單及既有 GAS/trial/booking 案例，新增的 scope 是實際跨程序資料庫寫入診斷，不替代既有案例。
- 可執行檔：examples/rsb-b003-registration.mjs；tests/rsb-b003-registration.test.mjs；tests/rsb-b003-verifier.test.mjs。開發 7/7 PASS（162.296 ms 全測試）；另一測試程序黑箱 oracle 1/1 PASS（389.621 ms 全測試），以不同合成輸入、各次子程序、新唯讀連線直接查原列、複合 PK 和 integrity_check；同一 Agent 編寫，非獨立子代理、人審或盲測。完整鍵 domain+scope+requestId；相同 payload replay、不同 conflict；交易內查及插入、資料庫 trigger 失敗後回復並恢復可寫。真並行、未知 COMMIT、身分授權、API、正式網站、SQL Server 均未驗。
- 本地 Git blob SHA：實作 9248510defcbce85cda88ca33ff6d2cdce70d729；開發測試 86f30873d17c14e09f39b9edf778f18e8f1e831a；oracle 5191e36d146dc0fbecb1c037e6a61b839d49d6e7。命令 node --test tests/rsb-b003-registration.test.mjs tests/rsb-b003-verifier.test.mjs。GitHub 既有 CI 增設同一測試階段，須查 exact head、實際 blob 與原始 log；提交不等於 CI 通過。B 從同版重跑或查獨立 runner、保留驗收狀態。
- 訓練執行接續：原主檔、有效決策、核心準則、當前任務及 B 交接保持唯一入口。每輪不重讀未變歷史全文；精確 SHA/blob 識別後按需讀有效條款，教材單元全文仍依 TD-004。依階段實際交付，已完成者不重做；不把讀取游標當能力。若無原生工具，保存候選及待驗證據，轉其他可實測專業任務。CI 尚待覆驗；不得認列 Insert 或完整 Agent 能力升級。

### RSB-B-003｜工程與排程交接實證（2026-12-10）
- 工程 commit 2da6486f91be91ade572f54e48572acc2da33e20，分支 ref、PR HEAD 及六檔回讀相符；原生程式三 blob 與本地實測完全一致。Actions 48569138863 / job 149232027529，RSB-B-003 診斷 step success，整套 CI 未完成（仍執行中），job in_progress/pending；原始 log 的完整核對尚未完成；不冒稱整套 CI 已通過。
- 本次為使用者直接要求的單一 Agent 實作及機器黑箱/外部 runner 覆驗，非獨立 AI、人審或 A/B 自主運作。RSB-B-003 工程診斷已有實測，執行機制問題尚未結案；B 下一輪核原始 log、完整 CI 與 A 新工程交付，實證跨排程完整閉環後方可結案。RSB-B-001/002、Insert L0、原教材矩陣及發布限制保留。
- 下一步：不重做已實測的診斷；若 SQL Server/原教材缺件仍存在，按 TD-005-R2 選另一個真實可執行專業切片。B 依新 prompt 查新 A 產物，不以本手動診斷作自主訓練成效。
