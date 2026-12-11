# C# 5.3.15 介面

本輪於 2026-11-29 完成。開發者交付介面替換測試與原件對照，QA 依相同的程式版本覆核。逐章登錄 L3，表示本單元有可重現的實作與正反測。[教材登錄](../curriculum-coverage.json)、[現行訓練主檔](../../AGENT_CAPABILITY_TRAINING.md#目前工作)

## 來源對照

| 來源 | 核對到的內容 | 用於哪一項驗收 |
| --- | --- | --- |
| 原課文與程式片段 | 範例先宣告一組屬性與方法，再由具體類別實作。自動產生的方法骨架仍可在呼叫時拋出例外。 | 分開驗成員是否完整、實作結果是否符合呼叫端預期。[原教材](https://hackmd.io/@johnsonnote/csharp_vsc_oop_interface) |
| 八張原圖與一份嵌入內容 | 前兩張圖整理契約和實作步驟。後六張依序呈現檔案位置、缺少成員的診斷、快速修正、屬性、方法及執行結果。嵌入內容僅調整版面。 | 逐圖對照，從「產生了骨架」追到「結果符合預期」。 |
| 現有工程程式 | `IWaitlistStore` 定義取消與資格覆核，`SqliteWaitlistStore` 實作。程式入口注入該服務，`BookingsController` 透過介面讀取結果並產生回應。 | 固定生產控制器，替換它收到的儲存實作。[介面與儲存](../../../examples/dotnet-waitlist/WaitlistStore.cs)、[注入位置](../../../examples/dotnet-waitlist/Program.cs)、[呼叫端](../../../examples/dotnet-waitlist/BookingsController.cs) |

課文原始位元組的 SHA-256 為 `dc8b053cb56facd5d6553bec01b52d64d5d984830fa10896634089c03cbf0a92`，與教材表相合。按原文順序計算八張圖各自的 SHA-256，再串接八段二進位摘要取 SHA-256，結果為 `d0970ac23015e0464334bade2eea92f0dda9e63373ca843deec8bd9fd2416cf2`。教材對介面的範例採純簽章，語言版本差異與替換條件已整理進[開發技能參考](../../../.agents/skills/implement-feature/references/csharp-interface-contract.md)。

## 實作與驗收

- 使用同一個 `BookingsController` 與同一組起始狀態。真 SQLite 實作與單執行緒記憶體實作各跑十二項檢查，包含無效與不存在的 ID、狀態衝突、資格更新、遞補、重送和跨場次隔離。
- 刻意讓類別漏掉 `ReviewEligibility`，編譯器以 `CS0535` 指出缺少的介面成員。另一個實作具備完整簽章，卻把等待中的取消錯回 404。同一個呼叫端的契約檢查依預期的 409 抓到差異。
- QA 在獨立的暫存副本移除記憶體實作的資格篩選。SQLite 照常通過，記憶體實作在預期遞補 12 號時選了已失去資格的 11 號，原檢查確實失敗。
- 本機以 .NET SDK 9.0.200 通過，QA 另行重跑也通過。這組測試以程式直接呼叫控制器，資料庫使用合成資料。HTTP 傳輸、正式環境與同時寫入的證據各歸其原測試。[測試程式](../../../tests/test_csharp_interface_contract.py)、[兩種實作與行為檢查](../../../tests/fixtures/csharp-interface/Program.cs)

從儲存庫根目錄執行下列命令。全新環境先還原既有範例使用的 SQLite 套件，空快取直接跑離線測試會得到 NU1101。範例以 .NET 9 示範，使用 .NET 10 SDK 與對應 ASP.NET Core 時把第一行的 net9.0 改為 net10.0。已有同版快取可直接執行第二行。測試在暫存目錄編譯反例。

```sh
dotnet restore examples/dotnet-waitlist/Waitlist.csproj -p:WaitlistTargetFramework=net9.0
python -m unittest discover -s tests -p test_csharp_interface_contract.py -v
```
