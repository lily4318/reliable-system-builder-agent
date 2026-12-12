# 工程 Agent 現行訓練主檔｜總任務書

2026-12-13 更新。目的與有效共識以[核心手冊](training/CORE_TRAINING_PRINCIPLES.md)為準；本檔只負責訓練路線、當前工作與導航。從[現行版本入口](https://github.com/lily4318/reliable-system-builder-agent/issues/9)定位已授權 branch，再讀精確 HEAD，不固定歷史 PR。

## 目前工作

### 現行訓練路線

依[已確認依賴與建站價值路線](training/reviews/2026-12-10-curriculum-priority-route.md)及[教材矩陣](training/curriculum-coverage.json)接續。176 已列單元保留（目錄 PARTIAL，空前置待核）。原五優先序、TD-004、TD-005-R2、TP-010、TD-007-R1、L0–L6 及安全驗收不減。

- P1 兩個並行專業軌：C# 型別、方法、OOP、泛型、Interface、Async、DI、日誌與測試，銜接 MVC 控制器、視圖、LINQ；資料庫主鍵/型別→NULL、索引、正規化→關聯與匯入/安全；SQL Select→Join/Union→CTE，獨立 Update/Delete→Transaction。其餘 SQL 依實際前置與原生方言能力推進。
- P2 跨層網站：前端、MVC 範本、ADO.NET、EF Core、Dapper（按需求避免重複同功能）、CRUD、身分權限、Web API、行事曆及圖表；以合成研究報名/預約驗 UI、Controller、Service、Repository、DB、後台、正反邊界、交易與改版回歸。
- P3 交付與陌生遷移：Git/發布/備份復原、報表、專題與 LINE/GAS/Sheets 整合；原工具及受阻教材按需補強，不刪減。詳細章號以已確認覆盤為準。必要測試、安全、權限及資料一致性自 P1 起即執行，不延到 P3。

### 優先工程交接

接續 [SQL 評估完成率與缺失值報表](training/任務書/sql-assessment-completeness.md)；先讀原任務指定的最小工程，直接完成可驗實作、正反測與保存。既有泛型工程九組原生測試已完成，其他待驗條件留原件。此切片亦供執行載體對照，完成後依下列路線及實證更新本處指向下一未完成任務，不重做已驗工作；詳細狀態只在原任務書。


### 後續選題

P1 兩軌依真實前置、可得原教材與執行環境、下游解鎖和建站價值選擇下一未完成工作。可接資料庫主鍵/型別、Select、C# 核心或 MVC；不固定題目，不以補充教材代原課。

### 暫緩／受阻任務

[SQL 3.2.1 Insert](training/任務書/sql-insert.md)：L0；RSB-B-001/002 未結案。具合格原教材及隔離 SQL Server 環境再驗初次、重複及失敗；獨立 QA 換連線核完整鍵、原列與新列。無新條件不重寫或重測候選。

## 整套團隊如何工作

讀核心手冊和當前任務→按需選[技能](../config/skill-catalog.json)、實讀教材及相關工程知識→真正實作/測試/修復→更新原件、回讀、接續。沿用[共同規則](../AGENTS.md#共通開工與交接)的權限及驗收；現有八角色十五技能十工作目錄按需使用，依核心手冊以實證新增、整合、淘汰或維持；不把減法當成永久禁令。[任務書範本](../templates/WORK_ARTIFACTS.md#訓練任務書)指引目標、範圍、成果、實測及下一步。

A 做工程與版本演進，按核心手冊第4節常設授權可推進合格整合、發布與隔離部署；B 只對新證據或問題獨立覆驗；[監督覆盤](training/工作區/04_訓練排程與覆盤/rsb-supervision.md)按需讀寫，保留未結案事項。工程和教材成效以各原任務、矩陣及精確 SHA 為準，不在主檔重複日誌。已有工程、案例和規格均保留；CI 或手動成功不等於排程自主交付。重要對話更新核心手冊有效共識，歷史留原決策與 Git。

## 接案與改期

沿[網站交付入口](WEBSITE_BOOKING_DELIVERY.md)及[範圍規劃](../.agents/skills/project-scope/SKILL.md)，已知規格不重問；先確認首版成果、期限、可用人時，改版替換受影響原任務與驗收。必要真人授權仍獨立。

## 工程成果索引（按需）

- [研究範圍與完整識別鍵](training/任務書/sql-scoped-identity.md)：既有成果及待驗事項由原任務書承接，B 按需覆驗。

- [SQL 指定時點預約報表](training/任務書/sql-booking-asof.md)：本地實測已保存，待 exact CI/B。

- [SQL 固定範圍鍵集分頁](training/任務書/sql-select-keyset-page.md)。

- [C# 泛型](training/任務書/csharp-generic-key-index.md)。
- [C# DI](training/任務書/csharp-di-lifetime.md)、[SQL 結構化查詢](training/任務書/sql-language-semantics.md)、[SQL 範例資料庫](training/任務書/sql-demo-db.md)。
- [MVC 專案範本](training/任務書/mvc-project-template.md)、[C# Interface](training/任務書/csharp-interface.md)、[教材摘要](training/任務書/curriculum-summary.md)。
- [網站交付與改期](training/任務書/website-scope-handoff.md)、[十五技能比對](training/reviews/2026-12-04-skill-package-comparison.md)、[工程知識](../knowledge/ENGINEERING_PATTERNS.md)。
- [原重構覆盤](training/reviews/2026-12-10-agent-subtractive-refactoring.md)、[歷史決策](training/DECISION_LOG.md)僅按需追溯。

## 十個工作目錄

- [01 需求與團隊手冊](training/工作區/01_需求與團隊手冊/README.md)
- [02 調查與訓練題庫](training/工作區/02_調查與訓練題庫/README.md)
- [03 當前任務與工程產物](training/工作區/03_當前任務與工程產物/README.md)
- [04 訓練排程與覆盤](training/工作區/04_訓練排程與覆盤/README.md)
- [05 唯讀教材與領域參考](training/工作區/05_唯讀教材與領域參考/README.md)
- [06 使用情境與需求來源](training/工作區/06_使用情境與需求來源/README.md)
- [07 工程案例卡](training/工作區/07_工程案例卡/README.md)
- [08 交付與成效紀錄](training/工作區/08_交付與成效紀錄/README.md)
- [09 功能服務與資料整合](training/工作區/09_功能服務與資料整合/README.md)
- [10 網站與應用介面](training/工作區/10_網站與應用介面/README.md)
