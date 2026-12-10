# SQL 3.3.1 Join｜指定時點的預約狀態報表

2026-12-11；使用者互動續訓，SINGLE_AGENT_ROLE_WORK / REPO_NATIVE；來源 HEAD dfedf8a6a4925b149392c512653fe6314e7ded0a。依 TD-005-R2 做可獨立工程，原課與原 Select 前置均未完整驗收，3.3.1 L0 不變。不認列無人值守排程。

## 目標與取捨

合成預約管理後台：每個已建立的預約一列，以可信 scope 與含端點的 cutoff 取當時最新事件；事件同時以較大 event_id 勝出（本 lab 的明示規格，非普遍業務政策）。尚無事件保留 NULL，未建立及未來事件排除。完整 scope+booking_id 聯結，參數化；不將 scope 參數當授權。固定 schema/不可變歷史，事件時間不得早於建立時間；不保證回填歷史後的重現性、跨請求快照、資料庫 ACL、真研究報表或效能。

沿用 TD004-SQL-JOIN-01 的母群、完整關聯鍵及右表資格規則；新切片是指定時點的完整事件選擇，而非重做多表聚合。比較 MAX(time) 後聯結（同時間可能多列）與 ROW_NUMBER 完整次序；後者先限制 eligible events 再排名，rn=1 放 LEFT JOIN ON，外層另固定輸出排序。參考 https://sqlite.org/windowfunctions.html；原課 https://hackmd.io/@johnsonnote/sqlds_sql_join 本次不可取得，歷史矩陣的圖/embed/原庫缺口仍保留；不代驗 T-SQL。

## 產物與實際測試

- src/sql_booking_asof.py，blob 38eb3161b388f6b5d029e2faac767a2c7e79c63e。
- tests/test_sql_booking_asof.py，blob 6140dd23f5f2103ceb58f8ce1347e28789abab5a。
- 本地 SQLite 3.46.1，python -m unittest discover -s tests -v（隔離目錄僅本測試）：3 tests OK，0.016s。固定 ties、時點邊界、跨 scope、無事件/未來事件；兩個故意錯誤查詢確實不符合固定 oracle（先排名後截止、把右表條件移 WHERE）；注入形字串、非法參數與前後 dump 不變；seed 517 的 60 預約、三 scope × 14 cutoff＝42 組 Python 逐筆 oracle 比較全部通過。同一開發者測試，不是獨立 QA。未執行完整 CI、SQL Server、正式產品或真多代理。
- 既有 Select 工程 3570ecca73f7a735ec29c336025e19b896392fa2 的 CI 48675475362/job 149612233733 原始日誌：4 個分頁測試 ok，626 tests 中 1 error：test_academic_app_real_browser_and_download，CHROME_TARGET_NOT_READY，TARGET_ENDPOINT_UNAVAILABLE、IO_WAIT、host_io_pressure=ELEVATED。原因尚未證明；保留完整驗收未通過，不跳過或弱化瀏覽器測試。

下一輪：B 按需覆驗本工程的完整 scope、同時間決勝、未來事件與 cutoff 排名前後差異及 exact CI；有真瀏覽器失敗再依現有診斷定位，不因本次新工程自行更改瀏覽器驗收。A 依 P1 選其他可行切片，原教材/原生 T-SQL 未得不升級。
