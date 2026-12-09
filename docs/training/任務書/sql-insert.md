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
