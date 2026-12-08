# SQL 3.2.1 Insert 語法

由開發者接手，QA 另開連線驗收，涉及欄位與唯一鍵的決定由架構師檢視。先修 [SQL 3.1.2](sql-language-semantics.md) 已在 SQL Server 驗證查詢語意。從[原教材](https://hackmd.io/@johnsonnote/sqlds_sql_insert)與[教材登錄](../curriculum-coverage.json)核對課文、附圖及版本。既有 SQLite 紀錄涵蓋部分 INSERT SELECT 的集合語意，本單元仍待原生驗證。

選一項會影響網站資料寫入的行為，例如建立名單時避免同一來源重複加入。使用專用測試庫與合成資料。先寫預期筆數、唯一鍵及第二次執行的結果，再實作、以新連線核對實際增加的列、原列是否保存及錯誤後狀態。若需指定識別值，分清來源行為、SQL Server 的 IDENTITY 規則及適用範圍，再決定本輪是否需要實測。

PM 根據可用時段及前輪實測分估製作、修復和驗收，免重問已知資料。QA 自行設計重複或失敗的一筆，核對前後資料，將結果回寫當輪任務與[唯一主檔](../../AGENT_CAPABILITY_TRAINING.md#目前工作)。
