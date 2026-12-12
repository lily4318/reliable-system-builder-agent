# SQL 3.2.4 Select｜固定範圍鍵集分頁

2026-12-11 手動 A run_now inline（非無人值守）。來源 HEAD 611b6b7d6c8ee4aab3f2a3f96407e054503762a4；原課 L0。

## 目標與依據

網站列表以 (slot, booking_id) 作全序鍵，固定已核准 scope，逐頁列出合成預約；不用 OFFSET，不因同 slot 遺漏或重複。原矩陣 3.2.4 已記部分 Markdown 及圖/embed/範例庫缺口，本輪原 URL https://hackmd.io/@johnsonnote/sqlds_sql_select 仍無法取得，依 TD-005-R2 做獨立實作，不認列全文學習或原 T-SQL。

## 成果與取捨

- `src/sql_keyset_page.py`：參數化 scope 與 cursor，slot 相同用唯一 booking_id 續頁，LIMIT size+1 判是否有下一頁，回傳最後可見列為下一 cursor；頁大小 1–100，拒絕 bool、跨 scope 及型別錯誤。
- `tests/test_sql_keyset_page.py`：固定 oracle 驗五種頁大小、同時段 ties、跨 scope、含 SQL 字串的 scope、空頁/邊界、無效輸入、原表未修改。
- 固定資料及可信 scope 前提；不是 public signed token、ACL 或資料庫快照；排序鍵變動/新增刪除時跨頁一致性、真 ACL、SQL Server 方言及效能另驗，不能把內部 scope 當登入授權。

## 實證與下一步

本地 SQLite 3.46.1，`python -m unittest discover -s tests -v`：4 tests OK；來源 blob 26fd06ed08e66e22319aa6146968ffc0db423dc6，測試 blob 22846e9e969967fdebb6a8313fd8c143856eb938。既有免費 CI 待同版驗證，獨立 QA 尚未執行。B 可用新資料集驗全序、每頁邊界、異常 cursor；未取得原課及原生 SQL Server 保持 L0。A 不重做本地已驗測例，可接下一個 P1 獨立切片；有新 CI 失敗才修復。


2026-12-11 後續 CI 回讀：3570ecca73f7a735ec29c336025e19b896392fa2 / [48675475362](https://github.com/lily4318/reliable-system-builder-agent/actions/runs/48675475362) / job 149612233733，四組 keyset tests 均 ok；完整 626 tests 有 1 error（Chromium TARGET_ENDPOINT_UNAVAILABLE / IO_WAIT / host_io_pressure=ELEVATED），未通過全回歸，根因未證。B 同對話 450 遍歷覆驗已存 rsb-supervision.md，非獨立 QA。保留 L0；不重做 keyset，不降低瀏覽器驗收。
