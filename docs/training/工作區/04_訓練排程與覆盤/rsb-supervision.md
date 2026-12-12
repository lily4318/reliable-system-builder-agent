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


## 2026-12-09｜RSB-B-001/002 PARTIAL / OPEN；執行策略修正
SOURCE_SHA: 63fad66c50d759d6180f326a05651f8c2252cce4
- A 最新 run 57a43b5b-5af4-832b-99b4-d7382971eb46 約62.74秒，結果同 run ID。五輪兩輪候選交付。commit/diff 僅原 sql-insert.md；靜態覆核四段 SQL：跨 statement 547 rollback、新程序重跑、獨立暫存鍵 2601/2627、雙向 EXCEPT/筆數/PK順序及 sqlcmd 非零退出均已設計，RSB-B-002 靜態修正通過，原生及獨立QA未驗不結案。完整匯入入口重複鍵傳遞、並行及未知提交仍待驗。矩陣 L0 正確。CI exact SHA run 48287169606 job 148244839234 success，原始日誌 gate_passed=true；非 Insert 原生證據。
- RSB-B-001 環境阻塞跨多輪未解；依授權已實際修改 A prompt，原1120字元保留，僅追加216字元；peek 回查完整相等、頻率不變、啟用不變。追加內容：

【2026-12-09 B 執行策略修正】來源及權限核對後立即完成一個最小可驗工程切片，不再以已知阻塞或修正方向作結。RSB-B-001/002 的候選已存在，先限一次有新證據的零額外費用原生環境查核；若仍不可用，本輪直接依 TD-005-R2 選另一個來源可取得且現有工具可實測的專業切片，實作、測試、保存回讀；保留 Insert L0 和未結案，不重寫候選、不以替代引擎冒充 SQL Server。原有全部安全及驗收條件不變。
- 驗收：A 下輪不得再重寫既有候選或只報環境；若不能取得零額外費用原生路徑，須交其他可實測切片的程式、測試與回讀證據。B 依下一輪實際結果覆驗策略，不以設定成功當能力提升。未證平台根因、互斥或獨立子代理。


## 2026-12-11｜RSB-B-003 OPEN / HIGH：執行層接續缺陷
SOURCE_SHA: f4b9022b5470aaa86245ba496221d2eae937ef73
- 實際 GET branch ref/PR #8 HEAD 一致，CI 48623969671 completed/success；A 最近 run 90a65e43-a7bc-8321-acdc-a9149951be03 約5.99秒，自報無遠端核對/新工程/測試/寫入。六配對週期未達 A 新工程+B 同版覆驗，下一輪仍停滯；不認列自主工程。主檔 blob c365449d652da2cd14934aac2fdf3098d2e82935 指舊 Async CI，任務書 blob 42c0047fa317bac43ff80c1d4fa92e5486df78c7 已存結果與下一步；狀態漂移已證，唯一根因未證。原 B 監督持久化缺口本次補新證據，不補寫逐輪歷史。
- 使用者確認執行層減法，具體修正：主檔不重複任務狀態，指定 C# 5.3.16 單一新工程，替換精簡 A/B 指令；保留原教材及原生/獨立門檻。以 A 實際新程式、正反測、原任務書、精確 SHA 回讀及 B 同版獨立覆驗為驗收；若仍失敗先區分乾淨對話/工程環境，不追加同類規則。此次互動修正不算 A 成果，001/002/003 仍 open，Insert L0，矩陣不變。


## 2026-12-11｜RSB-B-003 OPEN / HIGH：手動立即執行與定時執行對照
SOURCE_SHA: 0e63cc68e6b20e52badbab7ba4ac142d7a08f72b
- A 定時 run b3772ad7-d59c-832c-a977-3c8d49e7f6af，最新實際結果已 GET PR/主檔但未完成指定泛型工程、測試或提交。用戶要求 run_now A/B 均回 inline，本對話實作與審查；非新獨立排程 run、非獨立 AI。手動 A 工程 commit 0e63cc68e6b20e52badbab7ba4ac142d7a08f72b，六檔 blob 全文回讀一致，B 再 GET ref/PR/commit（父 3cc991e），獨立於程式自述查遠端六檔差異及矩陣 blob cb66b8f844de0abafe0c4c7c7755dff2f6ef7bf2 未變。手動工程寫入可用，定時執行尚未證恢復；對話/工具/資源差異仍待區分。
- 同 SHA CI 48668210998 查核 in_progress / not established；不以舊 CI 代驗。靜態審查 UniqueKeyIndex.cs 67b213f25558f5c4e18a2b164f0a16cfc46f9004、Program.cs c1a716b61be09e0ddb2d98be49834520ab522784、Python harness aaa053d96e7eee931041869f27f1d2eff21c08b7：局部字典、TryAdd拒絕重複、TryGetValue bool 區分 default、兩端驗證合理；同一對話開發/審查不能作獨立 QA。待補驗：建構 null key、晚期 enumerable throw、鍵驗證與 comparer 等價關係（例如忽略大小寫但只允許大寫的 predicate），明確定義有效鍵是否必須在等價類內一致；不是已重現故障。原教材未取得、本地缺 .NET，L0 不變。
- 驗收：原生 exact SHA log 六組及既有回歸、真正獨立 QA、原課全文與遷移按原門檻；A 下一個定時週期接新主檔與原任務，核 CI 後轉獨立 P1 工作，勿冒領手動產物或重複建泛型。若定時仍只查核，先採環境/乾淨對話對照，不新增規則、不改頻率。001/002/003 OPEN，Insert L0。不改其他排程/工程。

## 2026-12-11｜RSB-B-003 OPEN：新版入口與手動雙排程工程實測
SOURCE_SHA: 3570ecca73f7a735ec29c336025e19b896392fa2
- A/B run_now 均實際回 inline_run，同一對話依序執行，不能算獨立 AI 或無人值守。B peek A 最新定時 run 仍為 b3772ad7-d59c-832c-a977-3c8d49e7f6af，未更新成手動結果；不冒領。B 實際從 Issue #9 動態解析 branch/PR，GET ref/PR 一致，回讀主檔、核心手冊及新 Select 任務。重構版 611b6b7d6c8ee4aab3f2a3f96407e054503762a4 CI 48674246505 success。
- A 新工程 3570ecca73f7a735ec29c336025e19b896392fa2 父 611b6b7；B 比對 Git tree 只有新程式、測試、任務書、主檔與矩陣五檔有變，無刪除；遠端程式/測試 blob 26fd06ed08e66e22319aa6146968ffc0db423dc6 / 22846e9e969967fdebb6a8313fd8c143856eb938 與本地實測一致。A SQLite 3.46.1 四組 unittest OK。B 另用固定 seed 129、30組不同資料、三 scope 與五頁大小，以 Python 排序 oracle 驗 450 次完整分頁遍歷，全部通過；跨 scope cursor 拒絕通過；另實際重現跨頁修改排序鍵造成漏列，原任務已明示不保證變動資料跨頁一致，非固定快照契約缺陷，真網頁需按需求另驗穩定排序/快照策略。這是同對話不同測例覆驗，不等於獨立 QA。
- A exact CI 48675475362 查核 in_progress/pending；原 Select 教材仍缺圖/embed/原庫及 SQL Server，L0 不變；Insert L0 與 001/002/003 未結案。無需重改指令或重做已驗工程。下一輪自動 A 依原任務轉其他可行 P1 工作；B 收 exact CI 或新增問題，真正定時交付與獨立 QA 待證。


## 2026-12-11｜技能導航修正（IMPLEMENTED_CANDIDATE；定時驗證待完成）
SOURCE_SHA: 9c61dc63ad84b49d9034d35e3a4cb963b45a24ac
- A run 85290a43-2cc0-8329-92e4-485d41676af8 回報 implementation/SKILL.md 不存在；B 實際核 catalog blob 90d6fbcb8a8e780678639917e6ef8df68f41c83d、同版完整 tree（truncated=false）：15 個 skill path 全存在且互異；implementation 是 produces 而非 id；implement-feature 的 path 為 .agents/skills/implement-feature/SKILL.md；GET .agents/skills/implementation/SKILL.md 回 404，正確檔案 blob 51b7ca613aa006b8d77892068d076dc0ae5d321b 可讀。混淆可能導致錯誤定位，但無完整工具 trace，不能判唯一根因。
- 依使用者修正授權，替換 AGENTS 原技能定位句，統一以 catalog.path 原值定位，明示 id/produces/path 差異。A 最新保存指令已含依 catalog 實際 path，故不再修改排程或新增 alias、技能、管理層。保留原技能、教材、品質及授權。驗收：定時 A 實際從 catalog 讀正確技能並進入有效工程；結構檢查非獨立受訓者能力，RSB-B-003 不因此結案。此輪不接管 A 的泛型工程。


## 2026-12-13｜RSB-B-003 OPEN：雙排程執行載體退化與導航修正
SOURCE_SHA: 724827d039b02139a3ff57a42c54ece3c74e97e1
- 實際 peek A run 46779359-6abc-8325-9ddb-d69a2d6f8cd4（12/13 00:00，8.147秒）、B run b12be756-9014-8328-9e47-397f097bec1d（12/12 23:30，6.456秒），兩者最近25輪皆平台 completed，但最新 A 僅讀 Issue，B 未取 A/HEAD。HEAD/PR 自12/11 17:02未變。互動查同帳號 Issue/ref/PR/原件成功；未證全面權限故障。兩者 existing_chat、environment inherited/null，工具未提供模式、模型與執行資源修改欄位；無獨立載入環境對照，不能確定平台或長對話是根因。B 原持久化紀錄停於技能導航修正。
- exact 724827d CI 48750353249 原始 job 149864269439 證實九組 .NET 及634回歸。主檔仍導向已完成工程、A 指令仍有舊測例；依使用者確認修正主檔、原泛型任務及下一切片，基本 NULL/zero 舊 lab 不重跑，另作報表母群與三種缺失狀態。保留原教材及矩陣。此為互動修復，非 A 自主成果。
- 已在當前互動隔離 Python/SQLite 3.46.1 環境實跑固定資料 A/B/empty 三個預期及省略 scope 反例；A 回傳 (4,3,2,1,1,5.0)，B (1,1,1,0,0,20.0)，empty (0,0,0,NULL,NULL,NULL)。此僅確認可行工程環境和試題判別力，不是交付、獨立 AI 或三組實驗完成；正式契約空母群計數為0、平均 NULL。未找到 dotnet。新對話/工程載體自動觸發未證，不能用同對話 run_now 冒充。
- 依使用者同意的載體可替換方案，先精簡 A/B 日常指令至現行原件與實際行動，頻率維持；保留品質與常設授權。原 A/B 指令可從排程歷史及本輪對話追溯。不得把設定更新、CI 或本輪互動算成定時恢復；以三輪真實自主新成果、獨立覆驗及受訓者/使用者新對話另驗。001/002/003 OPEN、原教材成熟度不變。現有定時機制標尚未穩定可用，非永久停用。
