# 工程 Agent 現行訓練主檔

2026-12-10 更新。每次說「繼續訓練」，先讀這裡，再開啟本輪任務書。已確認的架構採八個工程角色、十五項核心技能、十個工作目錄與跨角色任務書。

## 目前工作

### 現行訓練路線（2026-12-10，使用者確認）

自本次起採用[依賴關係與建站價值優先路線](training/reviews/2026-12-10-curriculum-priority-route.md)。它取代「固定下一題為 SQL 3.2.1 Insert」的排程順序，不取代原五項成效優先序、TD-004、TD-005-R2、TP-010、TD-007-R1、八角色十五技能十工作目錄及任何安全或驗收門檻。176 個已列教材單元全部保留（目錄 PARTIAL），逐章成熟度依[原矩陣](training/curriculum-coverage.json)；空前置欄位待核，不等同沒有前置。

- P1 兩個並行專業軌：C# 型別、方法、OOP、泛型、Interface、Async、DI、日誌與測試，銜接 MVC 控制器、視圖、LINQ；資料庫主鍵/型別→NULL、索引、正規化→關聯與匯入/安全；SQL Select→Join/Union→CTE，獨立 Update/Delete→Transaction。其餘 SQL 依實際前置與原生方言能力推進。
- P2 跨層網站：前端、MVC 範本、ADO.NET、EF Core、Dapper（按需求避免重複同功能）、CRUD、身分權限、Web API、行事曆及圖表；以合成研究報名/預約驗 UI、Controller、Service、Repository、DB、後台、正反邊界、交易與改版回歸。
- P3 交付與陌生遷移：Git/發布/備份復原、報表、專題與 LINE/GAS/Sheets 整合；原工具及受阻教材按需補強，不刪減。詳細章號以已確認覆盤為準。必要測試、安全、權限及資料一致性自 P1 起即執行，不延到 P3。

每輪從最新矩陣及原任務書選可執行且尚未驗的工作：先核真實前置、可重用實證、合法原教材及原生環境，再比較下游解鎖數、網站業務價值、可重現性與交付成本。同一工程可支持多章，須逐章對照來源與證據，不重複計功。單元來源或環境受阻只暫停相關驗收，保留缺口與恢復條件，立即轉其他獨立可行切片；不得以官方補充教材或不同資料庫引擎代驗原課，也不將已驗單元重做。依原 L0–L6、完整教材、原生正反測、獨立 QA、陌生遷移及精確 SHA 回讀認列，不以提交或 CI 綠燈本身當能力提升。

### 優先工程交接

1. 優先查 [C# 5.4.2 DI 非同步 scope 工程切片](training/任務書/csharp-di-lifetime.md) 的 exact SHA `2c60060fc9d4b8be2f184aeff6ff5adb43451611`、[CI 48572397355](https://github.com/lily4318/reliable-system-builder-agent/actions/runs/48572397355) 原始日誌。原始 CI 617 項中 2 項失敗（SDK 偵測誤判及舊單任務導航）；本輪已交修正候選，待新 SHA CI 實測，有缺陷即修復/回歸，成功才保存工程實證，原教材未取仍 L0。獨立覆驗未完成不得冒稱。

### 後續選題

接續有來源與執行環境的 P1 C# / MVC / SQL 單元；C# Async/DI、主鍵與欄位型別、Select 為優先候選，非固定阻塞順序。若當輪無合格教材，可做有根據的獨立工程切片，明標與原課驗收的差異。

### 暫緩／受阻任務

[SQL 3.2.1 Insert](training/任務書/sql-insert.md) 保留 L0 與 RSB-B-001/002 未結案；有合格原教材及 SQL Server 隔離環境時，開發者驗初次、重複及失敗結果，QA 換連線核完整鍵、原列與新列。未具新可用證據不反覆檢測或重寫既有候選。

### 雙排程接續

RSB-A 自主訓練依本主檔選一項可驗工程階段，保存實際成果、測試、未驗及下一步；RSB-B 獨立監督核選題依據、可重用證據、exact CI、成熟度和跨輪接續，僅在有新問題或成果時更新原工作區04。兩個頻率及權責維持原決策，來源與版本按 SHA 核對，不再逐輪倒入未變歷史。RSB-B-003 Node 原生診斷已 8/8、616 項回歸與整套 CI success（48569138863），不重做；雙排程重構後自主交付及獨立覆驗尚未證實，不結案。詳[決策紀錄](training/DECISION_LOG.md)。不得將人工直接訓練或機器 CI 當成自主排程閉環。

## 接案與改期

使用者於 12 月 1 日確認的三段訓練已完成。今後接新站時先問首版成果、期限與可用人時。由 PM 自查工程實證、估算工程與 QA 的時間、寫清延後範圍。需求改版即替換原任務與驗收，再由另一位從主檔接手。[網站交付入口](WEBSITE_BOOKING_DELIVERY.md) · [範圍規劃](../.agents/skills/project-scope/SKILL.md)

## 最近完成的交接

[SQL 3.1.2 結構化查詢語言](training/任務書/sql-language-semantics.md)完成。未售商品報表在 SQL Server 的六組開發測例及七組獨立 QA 測例通過。明細多一筆 NULL 時仍保留真正未售的商品，原範例庫 31 表內容指紋一致。本章達 L3。[報表與重跑指引](../.agents/skills/implement-feature/references/sql-unmatched-rows.md)

[SQL 3.1.1 建立範例資料庫](training/任務書/sql-demo-db.md)完成。開發及獨立 QA 在兩個 SQL Server 空庫重建 31 表、471 筆，QA 逐值核對通過。已重現批次輸入回報成功但實際零表的故障，改為讀取完整批次檔並核對提交後回執。已驗誤選目標、重跑保留及交易回復，本章達 L4。[日後重建的操作指引](../.agents/skills/implement-feature/references/sql-server-demo-bootstrap.md)

[十五項技能比對與建置](training/reviews/2026-12-04-skill-package-comparison.md)記錄整套架構、技能組件和後續訓練建議。每項工程技能可查適用資源。做網站時，架構師交核准欄位與兩種版面，開發者可由資料產出離線清單，QA 可用實際截圖交新舊比對。陌生接手者完成巡迴書車題，實測六種寬度，修回手機比對工具並驗證可直接重建報告。產頁約 2 分 34 秒，驗收跨日，PM 估工須計等候及重驗。[實測紀錄](../examples/bookmobile/browser-verification.json)

[故事節改期與陌生需求覆驗](training/任務書/website-scope-handoff.md)記錄兩版範圍、交件與估時差異。接手者交出[首日兩場的離線網頁](../examples/story-festival/index.html)，獨立 QA 在 375 像素寬核對。工程活躍 1 分 57 秒，等候接續使端到端超過 25 分鐘。新版網站入口經另一道器材題覆驗，接案者沿用期限、先問可用人時，並引用上一案實際工時界定離線首版。

[MVC 4.3.5](training/任務書/mvc-project-template.md)完成真 HTTP 與資料庫正反測，[C# 5.3.15](training/任務書/csharp-interface.md)完成介面替換。兩章達 L3。[逐章證據](training/curriculum-coverage.json) · [先前的教材摘要交接](training/任務書/curriculum-summary.md)

## 已確認的目標與進度

專業訓練優先深入 C#、MVC 與 SQL，檢驗跨層維護與陌生需求下的取捨，逐步交付可操作的網站與服務。團隊自主完成有依據的工作，需要本人決定時再引導，跨對話靠同版產物接續。

教材可讀、逐章實作證據與工程成品分開驗收。當前統計從[公開教材表](training/curriculum-coverage.json)依章節重算，歷次結果可在當時版本追溯。

## 整套團隊如何工作

1. 接案先用全圖找既有能力與缺口。系統負責人讀當前任務，PM 確認交付目的、期限、可投入工時和團隊已驗能力。
2. 每輪寫一份任務書，列出來源、主責、預期成品、交接與停點。架構師定責任邊界，開發者交可驗的成果，安全及維運依題目參與。
3. 主責完整讀來源，解釋原理、條件與反例。先從[技能目錄](../config/skill-catalog.json)按用途找現成指引、範本或工具，補足實際缺口，再實作、正反測和修復。QA 按同版需求獨立驗收，學習評估者追蹤陌生接手者能否從日常入口取得組件並完成工作。[穩定訓練準則](training/CORE_TRAINING_PRINCIPLES.md)、[任務書格式](../templates/WORK_ARTIFACTS.md#訓練任務書)
4. 新需求經確認即替換主檔與受影響的任務、驗收及下一步。舊條件從現行入口移除，變更理由留在版本紀錄。收工寫回實際成果、未驗事項與下一位接手者。用沒有前文的工作階段從同一入口重讀，驗證選到的是否為新版。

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
