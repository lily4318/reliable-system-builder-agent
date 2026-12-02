# MVC 4.3.5 完整專案範本

本章由開發者交付，QA 使用同版程式與獨立資料複驗。逐章登錄 L3，涵蓋可重跑的跨層實作與正反測試。[教材登錄](../curriculum-coverage.json)、[可重用的技能參考](../../../.agents/skills/implement-feature/references/mvc-request-binding.md)

## 教材與實作對照

| 原教材 | 本案如何使用與查證 |
| --- | --- |
| 服務註冊、應用程式啟動與路由分工。教材註冊可產出 View 的控制器、示例服務與 SQL Server 的資料環境，建立應用程式後設定三條慣例路由。 | 合成程式註冊控制器與每次請求取得的 `IWaitlistStore`，用 `MapControllers` 讀取控制器的屬性路由。[入口](../../../examples/dotnet-waitlist/Program.cs) |
| 教材的 Admin Area 由 HomeController 的無參數 Index 產生 Razor 儀表板。頁面使用示例數值。 | 本案的路由提供預約 ID，JSON 轉為 `ReviewRequest`。欄位為可空布林值；控制器以服務結果決定回應。[控制器](../../../examples/dotnet-waitlist/EligibilityController.cs) |
| 教材以 DbContext 示範配置資料層。 | SQLite 實作在交易內更新相符且仍等待的預約並提交。實測從另一條連線讀回資料與收據。[儲存服務](../../../examples/dotnet-waitlist/WaitlistStore.cs)、[資料表](../../../examples/dotnet-waitlist/schema.sql) |

原教材含 20 段程式碼，共 48,047 bytes，SHA-256 為 `8bb41b4ee968bd315b5a64b7dcc2faa9761e77e75cf08c6e088cfaadf8575646`，與逐章表相符。49 張原圖依序涵蓋建案（1–4）、前端套件（5–14）、資料環境（15–18）、程式分層及安裝畫面（19–28）、啟動流程（29–30）、控制器與 View（31–36）、執行畫面（37–41）、範本註冊與清單（42–49）。圖檔逐張取 SHA-256 後串接二進位摘要再雜湊，得 `b04a8ba6d639cd8851f157696349e01803c288df7a9dd2b9e9e297fa0b827000`。嵌入頁是版面樣式。公開下載預覽的安裝包版本與截圖不同，核對限於頁面與用途。[教材原件](https://hackmd.io/@johnsonnote/vscode_template_full)

## 執行與獨立驗收

合成程式先對等待中的資料送出 JSON 布林值 `true`，取得 HTTP 204，資料由 0 變 1。沿同一路由送入字串 `"false"`，取得 HTTP 400 與欄位 `$.eligible`；全部預約及收據維持請求前狀態。這組對照可驗到框架處理輸入與資料實際寫入的位置。既有空欄位、資格規則與競寫等檢查沿用原測試。[可重跑的 HTTP 測試](../../../examples/dotnet-waitlist/verify_waitlist.py)

本機 .NET 9 通過十項 HTTP 情境。GitHub 另以 .NET 10 發布同版程式，十項 HTTP 與 606 項既有單元測試通過。[同版 GitHub 驗收](https://github.com/lily4318/reliable-system-builder-agent/actions/runs/46677284187)

QA 從同版七個原檔另行編譯 .NET 9，啟動獨立服務與含五筆預約、一筆既有收據的資料庫。先核准得到 204，文字 `"false"` 得到 400 與 `$.eligible` 錯誤，JSON `null` 也得到 400，但此回應無欄位錯誤；兩次拒絕都未動任一列或收據。最後送合法 `false` 得到 204，重開資料庫確認已撤回。四次請求與核對耗時 0.411 秒，十個 HTTP 情境整組另跑 3.594 秒。Razor 畫面、教材安裝包執行及真實部署留在各自的驗收範圍。
