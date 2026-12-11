# 資料庫 2.2.2／2.2.3 相關工程｜研究範圍與完整識別鍵

2026-12-11，使用者互動續訓（非定時 A 成果）；REPO_NATIVE / SINGLE_AGENT_ROLE_WORK；SOURCE_SHA 464a0fef11ba993dfd707d5331d3845b3f38610e。2.2.2 原課 https://hackmd.io/@johnsonnote/sqlds_primary_key 本輪不可取得；2.2.3 https://hackmd.io/@johnsonnote/sqlds_data_type 未完整閱讀。原課、前置及 SQL Server 原生驗收未完成，兩單元 L0 不變，不改矩陣。此為依 TD-005-R2 獨立可驗 P1 工程，非正式研究規格。

## 規格、原理、取捨
合成研究內受試者代碼是非空文字，按研究區分，保留前導零；同一研究內不得重複，跨研究允許同碼。訪視號為正整數，同人可重測但同訪視不得重複；拒絕跨研究錯誤關聯、孤兒與刪除尚有訪視的主檔。晚期失敗的多敘述交易須由 caller 回滾全部寫入。沿用 EP-03 的交易一致性、EP-09 的精確型別契約；既有 as-of/Select 報表以可信完整鍵為前提，此切片實際驗資料庫不變量，不重做報表。

普通 SQLite 的複合 PRIMARY KEY 可能容許 NULL，TEXT affinity 也可能將數字轉文字；STRICT TEXT 仍容許可轉換值。合成契約選 STRICT ANY + typeof CHECK、明確 NOT NULL、完整複合 PK/FK 以保留收到的 storage class，且每個連線於交易前啟用及驗證 FK。SQLite/Python driver 已轉換的 bool 或其他資料不能靠此 schema 恢復原始型別；空白/Unicode 正規化、大小寫政策須按研究規格，scope 鍵與 FK 不等同登入授權；不用 SQLite 語法冒稱 T-SQL，正式 DB/ACL、競寫與遷移另驗。官方補充 https://sqlite.org/stricttables.html 與 https://sqlite.org/foreignkeys.html 。

## 程式、測試及證據
- src/sql_scoped_identity.py，本地 Git blob 82376c82c88ff5d73378439f2a94210e8bdd374f。
- tests/test_sql_scoped_identity.py，本地 Git blob 3c7b68ee925cf2021e0e5a086b6525758d9a820a。
- 本地 SQLite 3.46.1；隔離目錄執行 python -m unittest discover -s tests -v：4 tests OK，0.013s。正向完整鍵、前導零與合法重測；反向重複、NULL、錯誤 storage class、孤兒、錯誤 scope、非正整數訪視；比對全部 dump 不變；先成功一筆再跨 scope FK 失敗，確認整筆 rollback；新連線未配置及交易內配置拒絕；弱 schema 實際接受兩個 NULL 鍵及數字轉文字反例。相同開發者驗收，非獨立 QA。無全庫 CI、真研究/網站、SQL Server 或多代理完成聲明。
- 接續：B 讀實際 blob 核對上述雜湊、exact CI 與反例；尤其確認每連線外鍵設定及 driver 型別限制。A 可依 P1 優先序轉其他未完成且可獨立執行切片，待 CI 不阻獨立工作；原 as-of 任務仍待 CI/B，已保留索引。原課未驗不升級。

## 2026-12-11｜接續及遷移實測（互動式立即執行 A，非定時、非獨立 AI）

來源 HEAD eac77caa355256b823c60a6d51a26effbc273837；原 src/test Git blob 均經本地 git hash-object 一致核對。原 3197cc9 exact [CI 48679838985](https://github.com/lily4318/reliable-system-builder-agent/actions/runs/48679838985) success。新本機 Python 3.13.5 / SQLite 3.46.1：先原 4 tests OK (0.012s)，再增加跨新 Python subprocess 以 mode=ro 讀已保存的合成資料庫，完整 scope JOIN 得 A/001=2、A/1=0；刻意省略 scope 得 A/001=3（跨研究錯計），foreign_key_check 空、原 SQLite bytes 不變。新 5 tests OK (0.639s)，本地新 test blob 34438350baab4e558bc6555ac756177ee51eea31。命令 python -m unittest discover -s tests -v（隔離目錄僅含同版原模組及該測試）。既有 implement-feature 技能的完整範圍鍵/關聯/母群原則已涵蓋，未另建重複技能。新 exact CI/B 待驗；不冒稱跨新 AI 對話、排程無人值守、原教材或 SQL Server 能力提升，L0 保留。

2026-12-11｜互動式機制查核：exact a032c8a82cc6cadd09320bba65393132a09130e2 / [CI 48706220180](https://github.com/lily4318/reliable-system-builder-agent/actions/runs/48706220180) completed/success，verify job 及 Offline unit tests step success。原生測試方法的個別 log 未重取；不能升格獨立 QA、原課或定時成果。B 按需覆驗；A 轉其他 P1 可行工作。
