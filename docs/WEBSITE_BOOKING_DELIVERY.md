# 網站與預約交付

適用 Draft PR #8 的新版預設操作入口。先查原專案、版本、已確認規格、既有工作紀錄及當前權限。沿用共同規則、資料權責與發布門檻。

| 使用者的話 | 入口 | 交付證據 |
| --- | --- | --- |
| 做網站 | website | 核准需求、設計／施工、表單、桌面與手機版、部署前驗收 |
| 接預約 | booking | 時段與資料收件、通知、管理流程與各服務回讀 |
| 繼續／幫我做 | resume | 上次已驗與受阻事項、接下來可先做的安全工作 |
| 逐步查看 | resume，一步模式 | 每次顯示一項可推進工作，待實測後回報 |
| 修復 | repair | 先取原失敗、受影響範圍、重現與回歸結果 |

自然語言由 Agent 解析，命令列接受表內字詞或英文入口 ID。在有授權的私人工作台，用已確認工作包中的 `website-`、`booking-` 或 `repair-` 任務 ID 明示分流。舊任務仍可走 resume。現有專案若只有原 repo，從原規格、版本及進度檔採用同一分流原則。

```text
python -m src.delivery_routes init --workspace <新私人資料夾路徑> --label <專案名稱>
python -m src.delivery_routes website --workspace <已授權工作區> --answers <現有答案.json>
python -m src.delivery_routes booking --workspace <已授權工作區>
python -m src.delivery_routes resume --workspace <已授權工作區> --stepwise
```

首次使用，在已有父目錄的私人位置選全新子資料夾，執行 init。成功回傳 WORKSPACE_INITIALIZED，並準備工作台、任務和學習紀錄。既有資料夾會拒絕初始化。website、booking、resume、repair 命令唯讀回傳可先做的任務、當前需確認的事項及建議技能。施工仍使用工作台原 start／finish、權限驗證、相依與版本。新站無既有工作包時，入口以原訪談規格預填，只列未答欄位並保留整份規格審閱。接續時先讀既有 scope、已交付成品和狀態，驗證之後才選下個步驟。

## 依任務取用技能組件

從既有[技能目錄](../config/skill-catalog.json)選本案需要的角色。每項 `resources` 說明何時讀指引、取用範本或執行工具。工作台的 `skills`、角色 `context` 與平常的「做網站／接預約／修復／繼續」入口都回到這份目錄。交付入口的 `skill_packages` 只列該路線的技能及其組件。

參考畫面要改成網站時，架構師填[版面交接](../.agents/skills/architecture-design/references/website-layout-brief.md)。若首版是離線唯讀清單，開發者從[實作技能](../.agents/skills/implement-feature/SKILL.md#網站製作組件)以核准欄位產生單頁。QA 用[版面驗收](../.agents/skills/test-and-acceptance/references/website-visual-review.md)實測，必要時留下並排圖。功能、資料寫入與發布依各自原有的施工及驗收路線。

## 網站路線

1. 新案先確認誰要用第一版完成什麼、最晚何時要用、有哪些人及可投入的工時。日常對話只問會改變首版的缺口。入口的 `opening_intake` 同時給出開場用語與原答。已有交期就沿用，只補問仍缺的人力或工時；資訊齊全便直接界定首版。完整 13 題留在後續可編輯規格。PM 在進入設計前核對相近成品與驗收，以可查證的依據列出首版、延後項目、工時區間及假設。缺證據的功能先安排最小試做。
2. 需求、素材來源、頁面與手機體驗交 architecture-design 和 implement-feature。必需表單使用可測驗收資料。若預約服務未備妥，保留相容的預約入口，將相關阻礙記入原工作包。
3. 由 test-and-acceptance 實核桌面與手機、鍵盤與表單、錯誤與空狀態，再保存精確版本及結果。現階段可交候選成果和部署準備，任何外部操作須具獨立授權。

## 預約路線

1. 核對可用時段、名額、取消／重複規則、最少必要資料、各角色可訪問範圍及現有網站整合點。在本機樣本先核准測試工作包。
2. 依核准範圍串接處理、資料表及通知的各層契約。只有當前步驟確需本人登入、授權或決策才交接，給當步服務入口、按鈕或欄位、預期畫面與錯誤接續。其餘能安全施工的工作繼續。
3. 用同一測試代碼核表單、處理結果、原始紀錄與對應通知。驗重複送出、名額不足、通知失敗、唯讀對帳、同鍵復原及隔輪接續。發布、正式收件及真人驗收各自核對。

## 這輪可重現案例

```text
python -m unittest discover -s tests -p test_academic_booking_delivery.py -v
```

案例使用可呼叫的本機 WSGI 表單、既有 SQLite 名額／請求對帳及獨立的本機通知回條。故障時保留已提交的預約，先查回條，再以同一測試代碼完成通知。工作區新程序透過命令列讀回當前阻塞及已完成資料。GAS、Sheets、LINE 皆為本機合成證據，真瀏覽器版面、外部服務與新聊天須另行驗收。樣本通知儲存採唯一鍵，實際通知供應商須另核同鍵及投遞確認機制。
