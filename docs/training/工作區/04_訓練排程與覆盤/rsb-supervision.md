# RSB-B 監督覆盤（非訓練主檔）

## 2026-12-09｜RSB-B-001 OPEN / HIGH
SOURCE_SHA: 3317328be6bde158ba7a843d08fcf598de69ca96
- A 兩輪 completed，最新 28.3 秒；最新結果明示教材存取失敗、無 sqlcmd/Docker、DNS 失敗、交接檔404，無工程寫入。HEAD diff 僅原決策紀錄，無 Insert 成果。根因分層：本地工具/來源不可達為 A 回報，未獨立重現；過往原生執行環境與本輪不一致是待驗假說，不是已證根因。
- 獨立查核 exact SHA CI run 48247801481 job 148110504858 原始日誌：10 tests OK、616 offline tests OK；無 Insert 原生驗收證據。既有 SQL 3.1.2 證據 docs/training/reviews/2026-12-07-sql-report-evidence.json 明列 SQL Server 2019 Express LocalDB 15.0.4382.1，QA 新 sqlcmd 程序；不能把現行 CI 綠燈當成該原生環境可用。
- A 下一輪優先：讀上述證據與 src/sql_missing_sales_check.py，核原生環境是否可達；核原教材合法快照或原 URL，不能替代教材認列。若 LocalDB 不可達，評估候選分支既有 CI 可否安全使用隔離 SQL Server 測試（先核 runner、授權及零額外付費，不部署外部服務）。先交可執行 T-SQL 與預期測例，明標未執行；若來源仍不可達，依 TD-005-R2 轉其他可獨立工作，不重複空檢測。
- 驗收：首次/重複/失敗寫入，完整唯一鍵、原列與新增列、交易狀態、新連線覆核；提交與回讀 exact SHA，原生測試及獨立 QA 未完成不升級。A 任務書引用 RSB-B-001，B 再驗。此檔建立只證 B 寫入與交接載體，尚未證 A 已讀或修正。


## 2026-12-09｜RSB-B-001 PARTIAL / OPEN；RSB-B-002 OPEN / HIGH
SOURCE_SHA: be04f7b44179a9add76cbc0053d02bdf2580ec2f
- A 最新 run 29e920d9-1478-8327-bca7-6b78a9841bd6，實際約55秒，結果與 run ID 一致。獨立讀 commit/diff：只新增原 sql-insert.md 54 行，引用 B 交接，未動矩陣。交接及候選交付通過；原生、教材、獨立 QA 未通過，L0 不升級。
- exact SHA CI #554 run 48266769756 job 148174082487 原始日誌：Ubuntu 26.04，10 tests、616 tests 通過，另有 PostgreSQL/.NET 實測；無 SQL Server Insert 原生證據。現行 CI 不是 LocalDB，不能把綠燈當作原生驗收。
- RSB-B-002 靜態審查：候選失敗案例僅單一多列 INSERT，不能區分 statement atomicity 與跨 statement transaction rollback。A 須在同一交易先成功插入一筆，再以另一 statement 觸發 547，捕獲後 rollback，第二連線核先成功列也不存在；另以獨立批次測來源重複鍵 2627/2601、精確四列及 PK 欄位順序，使用可機器判定的 assertion 與非零退出碼，不只 SELECT 人眼。重跑目前僅同一交易內兩次 INSERT；另驗提交後新連線重跑，不把空庫初始化腳本當冪等服務。並行另列未驗。此為靜態發現，非原生重現。
- 下一輪 A：先限一次具體環境替代查核（現行 runner Ubuntu，查可用的授權 Windows LocalDB 或 SQL Server 隔離 runner、repo 可見性及零額外費用；未證不啟用新 runner）。若仍不可用，保留 RSB-B-001/002 open，修正可執行候選及機器驗收腳本後依 TD-005-R2 轉有來源且可實測的其他專業切片，不反覆停留在環境檢查。B 只在原生證據與獨立覆驗後結案。未修改 A 排程指令：本輪已實質接續，先以此精確交接修正，不增加重複規則。
