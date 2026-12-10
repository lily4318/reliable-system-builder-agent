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

1. 優先查 [C# 5.4.2 DI 非同步 scope 工程切片](training/任務書/csharp-di-lifetime.md) 的 exact SHA `2c60060fc9d4b8be2f184aeff6ff5adb43451611`、[CI 48572397355](https://github.com/lily4318/reliable-system-builder-agent/actions/runs/48572397355) 原始日誌。原始 CI 617 項中 2 項失敗（SDK 偵測誤判及舊單任務導航）；修正版本 9e2f213 CI 48575603481 原始日誌證實六組 .NET 10 DI 與導航正反測通過；619 項回歸有一項 Chromium readiness error，整套未過。先核最新同版 CI 及必要瀏覽器修復，不重做已過切片，原教材未取仍 L0。獨立覆驗未完成不得冒稱。

### 後續選題

接續有來源與執行環境的 P1 C# / MVC / SQL 單元；C# Async/DI、主鍵與欄位型別、Select 為優先候選，非固定阻塞順序。若當輪無合格教材，可做有根據的獨立工程切片，明標與原課驗收的差異。

### 暫緩／受阻任務

[SQL 3.2.1 Insert](training/任務書/sql-insert.md) 保留 L0 與 RSB-B-001/002 未結案；有合格原教材及 SQL Server 隔離環境時，開發者驗初次、重複及失敗結果，QA 換連線核完整鍵、原列與新列。未具新可用證據不反覆檢測或重寫既有候選。

### 雙排程接續

RSB-A 為主動工程執行端，依 P1–P3 交付原任務真實成果；RSB-B 採條件式深度監督：新工程、終態 CI、成熟度變動、新安全/寫入風險、新阻塞證據或兩輪無實質進展才深入。無新證據簡短確認即結束，不增重複報告或 commit；兩輪無進展做一次可區分根因的診斷，第三輪安全替代或標未可用。重大安全/未知寫入立即停相關操作，不等排程。B 只寫原工作區04，有新 issue/覆驗才更新，不接管 A；A 不因待驗停止其他獨立可行工作，被審項不得提前升級。維持原頻率，先六個配對週期可逆試行，至少 A 真實新工程及 B 同版覆驗；未證不稱恢復。RSB-B-003 Node 診斷已 8/8、616 回歸及 CI success（48569138863），不重做，001/002及003自主閉環未結。詳[確認決策](training/DECISION_LOG.md)及[整體減法覆盤](training/reviews/2026-12-10-agent-subtractive-refactoring.md)。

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

2026-12-10 使用者確認整體減法重構：保留八角色、十五技能、十工作目錄及176已列教材單元，按需採四責任視角，不新增角色或管理層。依[共通開工與交接](../AGENTS.md#共通開工與交接)及[技能目錄](../config/skill-catalog.json)，以五步分組，不取代原依賴、TD-004 七階段或獨立守門。

1. 定位：核最新正式來源、版本、授權、原進度、實際工具及必要案例。
2. 確認必要設計：同一次需求、範圍、架構及工作包，已知不重問；新網站仍完整規格人核，重大變更重驗。
3. 工程：沿原任務選最小垂直切片，專業深學、實作、正反測、除錯及修復。
4. 驗收：同版原生測試、必要 QA/Security/SRE/真人及發布門檻獨立判斷；未驗不放行。
5. 保存接續：原任務書、工程證據、適用知識及下一步回讀；有新決策才入決策紀錄，原矩陣僅合格才升級。需求變更替換受影響原件與驗收，舊條件由 Git 追溯，無前文接手者從同入口確認新版。

四責任視角及六組導航只是既有工作分組。十個路徑、公開技能 ID 與產物契約原樣保留。第一切片只集中十二技能共通指令及上述日常流程，不搬遷專業知識或改工作台程式；完整回歸及實際效率待驗。詳[整體減法覆盤](training/reviews/2026-12-10-agent-subtractive-refactoring.md)、[核心準則](training/CORE_TRAINING_PRINCIPLES.md)、[原任務書範本](../templates/WORK_ARTIFACTS.md#訓練任務書)。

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
