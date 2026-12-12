# MVC 請求如何走到資料庫

追一個可觀察的結果。從程式入口找出服務註冊與路由，再定位控制器參數、業務條件、資料寫入及對外回應。記下每層負責的判斷和能驗證它的原件。

在候補範例，路徑選中 action 並提供預約編號，JSON 內容轉成帶可空布林欄位的請求物件。合法的資格更新會寫入 SQLite；型別錯誤由 MVC 回傳欄位錯誤。另一種 400 也可能來自控制器對缺值的判斷。驗收時分別檢查錯誤欄位、資料列及既有收據。直接呼叫 C# 方法適合驗業務回應，HTTP 繫結另用真請求覆核。

套用其他 MVC 教材時，先核對慣例或屬性路由、服務生命週期，以及資料驅動程式。以 Razor 呈現畫面的範例，適合對照啟動與責任分層；若工作需交付 JSON API，應另從輸入、回應及儲存取得證據。[原教材](https://hackmd.io/@johnsonnote/vscode_template_full)、[Microsoft 對自動 400 與繫結來源的說明](https://learn.microsoft.com/en-us/aspnet/core/web-api/?view=aspnetcore-9.0#automatic-http-400-responses)、[實測與適用範圍](../../../../docs/training/任務書/mvc-project-template.md)
