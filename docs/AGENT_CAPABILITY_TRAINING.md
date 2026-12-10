# 工程 Agent 現行訓練主檔

2026-12-10 更新。每次說「繼續訓練」，先讀這裡，再開啟本輪任務書。已確認的架構採八個工程角色、十五項核心技能、十個工作目錄與跨角色任務書。

## 目前工作

下一題是 [SQL 3.2.1 Insert 語法](training/任務書/sql-insert.md)。開發者核讀原教材，選一項網站新增資料的行為，預測初次、重複及失敗結果，再以 SQL Server 專用測試庫實作。QA 換連線驗原列與新列，架構師按需要核對完整鍵。

### 目前執行機制修正（2026-12-10）

雙排程曾長期停在來源查核；已在原任務書交付 RSB-B-003 合成 Node.js 原生資料庫診斷，開發 7/7、另程序黑箱 1/1 通過，GitHub CI 同一診斷階段 success。原生 SQL Server Insert 仍是未結案教材單元，L0 不變。原雙排程已精簡替換且頻率不變；工程執行與證據監督分工，下一輪由 A 交付未驗的專業切片、B 覆驗真實結果。不得把手動工程或機器驗收當作已證明自主排程能力。詳 [原任務書](training/任務書/sql-insert.md) 與 [決策紀錄](training/DECISION_LOG.md)。整套 CI 及排程自主閉環仍須按當前證據確認。

### 並行專業切片（2026-12-10，候選待驗）

原 SQL Insert 不變，依 TD-005-R2 先推進 [C# DI 非同步 scope 工程切片](training/任務書/csharp-di-lifetime.md)。原教材本次未取，L0 不升級；原生 CI 和獨立 QA 待驗。176 單元的 [依賴與訓練路線分析](training/reviews/2026-12-10-curriculum-priority-route.md) 為建議，未取代正式方向。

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
