# 整體 Agent 減法重構評估（2026-12-10）
狀態：DISCUSSION / PROPOSED / NOT_APPROVED。基準 e950b558f10f929a995ba2d9bcab29633c4145d0，PR #8 open draft。使用者要求逐查八角色、十五技能、十工作目錄、工程流程與知識保存，先不刪能力。此為分析，非第二主檔或已核准變更。

## 可核對證據及範圍
- Git tree recursive 407 entries、truncated=false；十工作目錄僅10 README+04/rsb-supervision.md，不是十個獨立資料庫。
- config/skill-catalog.json 十五 skill ID、獨立 requires/produces/role/resources；另有 reliable-system-builder wrapper，不是第16專業技能。八 .github/agents 指令全文核對；十五 SKILL 完整字串逐項統計與重複段比較，長文件依章標及相關段靜態分析；並非逐段技術原理驗證或執行測試。
- 十五 SKILL 71045字元（工具字串長度）；12具有共通開工/交接語句，開工段正規化前置欄後12相同，交接段正規化產物欄後11相同；TD-003 段 project-intake/deployment 相同，GAS-ACCESS-SESSION-001 debug/deployment 相同，研究專案成員權限段 architecture/security 相同。implement-feature 15525、test-and-acceptance 14149、architecture-design 9374，共39048約55%。長度非 token、實際延遲或能力指標。QA/Evaluator 的陌生網站前後比較整節同義且文字相同；多角色共通開工、安全、TD004及交接文字亦重複。重複專業角度不等於無用。
- START_HERE、AGENTS、原主檔、CORE、ARCHITECTURE、TEAM_WORKBENCH、WEBSITE_BOOKING_DELIVERY、WORK_ARTIFACTS、agent-policy、ENGINEERING_PATTERNS、catalog、src/team_workbench/workbench_tasks/workbench_learning/delivery_next_step/delivery_routes/engineering_workflow/capability_workbench 核用途/介面/相關段。ARCHITECTURE 歷史七角色敘述未列 PM，角色內歷史七角色及現行八角色並存；工作區03仍指唯一當前任務書，須區分新唯一優先及受阻清單。tests/test_training_navigation.py 仍強制十目錄、入口及分類；物理刪除將改契約。無全庫呼叫圖、實際 token/成本、私有工作台資料或本輪原生測試；不判定程式死碼、平台根因或估算速度增益。

## 八角色：保留 ID，按責任組合日常調度
| 角色 | 建議 |
|---|---|
| system-lead | 保留來源、權限、依賴、接續；與PM合併一次協調對話，不能代人核准 |
| project-manager | 按需啟用範圍、工時、變更、停止；簡單案一頁；不另設管理任務池 |
| architect | 保留資料模型、架構取捨、規格版本；與開發者可同一工作包，必要設計審查保持 |
| developer | 主動工程主責；實作、除錯與開發測試同循環 |
| qa-uat | 保留獨立驗收、外部oracle、真UI/UAT；不可由開發自證 |
| security | 保留拒絕權/安全邊界，按風險深查，基礎安全每輪適用 |
| devops-sre | 版本、CI、部署與復原；僅有相關任務或異常時專責；不合併發布授權 |
| learning-evaluator | 逐章認列、去重、陌生遷移與實際能力評測；不再日常重學或替QA重跑；有證據才蒸餾 |

四個日常責任群：協調（lead/PM）、工程（architect/developer）、驗收（QA/security/SRE 按需）、學習（evaluator）。群不是新角色、流程層或八個真子代理。QA、security、發布、人審、陌生評測的獨立性保留；無獨立工具如實待驗。

## 十五技能：保留公開 ID、產物/前置與呼叫相容
| ID | 建議與不可刪能力 |
|---|---|
| project-intake | 與 requirements-spec/project-scope 共用已知需求一次收集；保留草稿與核准分離 |
| requirements-spec | 保留穩定 ID、拒絕/未決、來源/版本及驗收 |
| architecture-design | 保留方案取捨與資料契約，長專業章移按需參考，先驗引用完整 |
| task-planning | 與 resume-project 共用原 next_ready/DAG；保留 revision/worker fence |
| implement-feature | 與 debug-and-repair 同工程循環，專業技術章按需；保留真正程式 |
| debug-and-repair | 保留重現/最小負例/未知寫入；部署異常共享同案例引用 |
| test-and-acceptance | 保留獨立 oracle、真UI、正反邊界與回歸，不與 Developer 合併放行 |
| deployment | 按需執行；版本/備份/回退/外部授權獨立 |
| security-review | 按風險深度；原 fail closed/權限不變 |
| learn-from-feedback | 與 knowledge-distillation 共用單一學習流程，保留原始候選與審核差別 |
| knowledge-distillation | 只對新實證去重、適用條件、反例與採用；不直接升級 |
| resume-project | 日常簡短接續，使用原工作台選擇器，不重複任務池 |
| project-scope | 與 intake 共用一頁確認，不重問；保留使用者範圍/工期決策 |
| project-control | 與 resume 共用真實狀態；僅新變更/延誤/阻塞深查 |
| delivery-review | 只在階段交付或需停止時啟用；不取代獨立驗收與發布核准 |

優先精簡：將12共通段落移由現有 AGENTS 權威條款及 catalog 前置/產物作引用，不另建規則中心；TD003 同一新手指南；GAS案例及研究權限原理單一原件，角色保留特有實作、拒絕與驗收視角。長 skill 採入口＋原 reference/EP/案例深讀；保留全部技術內容、來源、限制、命令、原 link/anchor，相依與檢索需回歸。不要先大搬家或把十五 ID 實體合併；有實證才考慮相容 wrapper、遷移及回退。工具端 artifact types 不能因流程合併就失效。

## 十目錄：保留實體，合併導航視角
01需求與團隊手冊+06使用情境與需求來源：一組來源導航，保留公規與私人原話隔離。
02調查與訓練題庫+05唯讀教材與領域參考：共用原矩陣，選題與原教材證據不同欄位。
03當前任務與工程產物：唯一優先交接及受阻清單；修正README舊描述，不新增任務池。
04訓練排程與覆盤+08交付與成效紀錄：一組證據導航，B 例外監督檔與 QA 驗收仍分權。
07工程案例卡：保留按需 EP/CASE 索引，不複製原日誌。
09功能服務與資料整合+10網站與應用介面：一個垂直工程工作包共用需求及版本，保留服務/資料/API 與UI/手機/可用性兩種驗收。
上述為六組導航（01+06、02+05、03、04+08、07、09+10）；十個實體路徑全留，現有導航測試與原連結不改。合併實際執行和索引而非為縮目錄數搬資料。

## 工程流程與知識保存
- 使用單入口（任務目的/授權/精確版）→一次必要規格/範圍/設計→最小垂直切片與開發測試→同版機器及必要獨立驗收→原件回讀保存/下一步。五步是閱讀和工作分組，不新增狀態機或刪除原獨立 gates；新站、改功能、除錯、接續按需分流；低風險不重訪談，未核准新站不得施工。A 主動工程、B 條件式監督為上一提案（尚未核准），本次不實作。
- delivery_routes 負責意圖/初始化；delivery_next_step 唯讀選下一步；engineering_workflow 依證據建議且不授權；workbench_tasks 真私有 task revision/恢復；team_workbench 持久 context/handoff；workbench_learning 私人學習與公共 CASES 檢索。互有狀態語意但不是證實重複實作；不另建引擎，也不刪既有交易/權限。capability_workbench 是離線 AST/結構評測，非真LLM/程式驗收；歷史評測改按需，不任意刪回歸；以現有CI區分常規/特定評測需另核風險及時間，不削弱 gate。
- START_HERE 只導航、AGENTS 共用規則、agent-policy 原機器權限、CORE 穩定訓練原理、主檔現行狀態、DECISION_LOG 確認與歷史（316431字元基準）、任務書本輪實證、矩陣逐章狀態、reviews 深度分析、EP 通用原理/索引、CASE/TEST/CI 原始證據、PRIVATE_WORKBENCH 私有授權資料。每種資訊一個權威原件，其他處只鏈結 ID/SHA/適用狀態，不把同一技術解法全文抄入多角色/技能/紀錄；歷史留 Git，不抹去。EP14/CASE 程式種子與索引須保持候選/審核/私人退休與前置語意，不擅自遷移。
- 實證上 source-only 讀取不需要私人SQLite；授權私有工作台才用原交易、版本、依賴與復原，不能為簡化繞過。READ_ONLY/REPO_NATIVE/PRIVATE_WORKBENCH 三模式不互相冒充。所有安全、資料倫理、獨立 QA、L0–L6、176教材、P1–P3、原五優先、TD-004、TD-005-R2、TP-010、TD-007-R1、八角色十五技能十目錄維持。

## 建議採用次序及驗收（待使用者確認）
1. 先小範圍刪減日常流程：角色/技能按需，共通開工和交接從原 AGENTS 引用；優先以原已驗 C# Interface/MVC 或網站改需求作對照，不重做能力章節。保留兼容 ID/資料/原規格，測入口、缺件、版本競寫/未知POST、獨立權限與輸出。
2. 其次用既有 EP/refs 把重複專業段收斂；一個知識簇一次，檢查所有採用/反例/來源及連結，不先整庫遷移。工作目錄先做導航減法而非搬移。
3. 雙排程按上一提案先保留頻率、B 只查新證據/異常；若核准再做6配對週期。用相同合成需求/授權/環境比較實際工程產物、原生正反測、交接成功、必要人工介入、重複閱讀/文件更新、耗時，非自評百分比。必要時新陌生案例、獨立評審；CI 不能代替。驗收一項真A交付+B同版覆驗；失敗回退該切片，不盲目擴重構。缺工具或原教材維持未驗；不改成熟度。
4. 不建新角色、技能、任務庫、評分器、管理層；不把減法重構本身變長期訓練主題。優先完成當前 C# DI 原生 CI，然後回 P1 專業訓練。若使用者不批准，保留原路線與排程。
本次僅分析、保存提案。未跑本輪工程測試、未變更正式主檔、catalog、角色、SKILL、工作區、矩陣、排程、程式、正式發布或外部專案。


## 2026-12-10｜使用者確認及第一切片（CONFIRMED / IMPLEMENTED_CANDIDATE）
- 明確採用整體減法與條件式監督，原提案留歷史；8/15/10、176、全部驗收不減。基準 3cf8679801c33c05294424639e823794bec49346。
- 十二 SKILL 只替換共通開工/交接段，前置/產物與原 catalog 相符；工具端逐檔逆向替換比對整份原文相等，12/12 正例、60/60 變造反例拒絕（缺開工、錯產物、重複開工、舊交接、錯 anchor）。共 67730→65798 字元，AGENTS 增616字元，淨減1316；非 token/速度實測。既有導航測試增 catalog 契約正反測，待 CI。三 PM 技能、角色、目錄、矩陣、程式執行器、專業段未改。正式主檔採五步分組及條件監督；B 原頻率先六配對週期，設定與運行分開驗收。
- 原 CI 48575603481/job149255278231 完成 failure，原始 log 證實 DOTNET-DI-LIFETIME-PASS net10.0 六組及兩導航正反測 ok；619 tests、1 error 為 test_academic_app_real_browser_and_download Chromium readiness timeout (PORT_FILE_MISSING/SLEEPING/PROFILE_PRESENT/KERNEL_FUTEX_WAIT/ELEVATED/DBUS_UNAVAILABLE)，不等於功能失敗或證明暫時性。保留原測試及教材 L0，待 exact SHA 全回歸。無新專業能力分級。下一步先核新 CI 和 A/B 實證，不擴大搬遷。
