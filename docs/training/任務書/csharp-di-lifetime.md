# C# 5.4.2 DI 相關工程切片：非同步 scope 所有權
2026-12-10；候選，原教材單元 L0。SOURCE_SHA d56697305aca45dad676cff144d60bf91b58c6c6。
使用者要求恢復 C#/MVC/SQL 專業訓練，不再重做 RSB-B-003。原教材 https://hackmd.io/@johnsonnote/csharp_vsc_oop_di 本次 web 正文及 /download 不可讀，本地 DNS 失敗；Project/Library 未定位原教材，不使用其他來源冒充。原主檔的 Insert 不被替換，依 TD-005-R2 做獨立工程，非完成 TD-004。原矩陣未修改。
 
## 來源與蒸餾
- Microsoft 官方 .NET DI 概念 https://learn.microsoft.com/zh-tw/dotnet/core/extensions/dependency-injection/overview 、使用與設計 https://learn.microsoft.com/zh-tw/dotnet/core/extensions/dependency-injection/guidelines 。建構子顯示依賴，容器決定生命週期及釋放；長壽命工作者不能捕獲短壽命資源；每次工作建立及等待非同步 scope，成功、異常、取消皆由 scope owner 清理。避免 service locator 擴散，只有工作邊界以 scope factory 組合 scoped job。禁止把任務取消與真交易 rollback 混同。
- 既有 C# 5.3.15 Interface L3、MVC DI test_dotnet_mvc_layers.py 已驗 scoped/transient/singleton 及 captive rejection；本切片不重做身份探針，新增的是 await async disposal、故障/取消和並行隔離。適用 EP-09 責任契約與 EP-11 外部候選實際驗收。
 
## 工程與驗收
- tests/fixtures/csharp-di-lifetime/ScopeRunner.cs：singleton worker 透過 IServiceScopeFactory 每工作新 async scope，typed scoped job，合成 async disposable 資源與可觀察 ledger。
- Program.cs：六組檢查，正常完成前已釋放；fault 確切例外及釋放；預取消不配置；進行中取消釋放；並行兩個 scope 及報表遷移；後續預約可執行且 6 scope 均恰一次釋放。
- tests/test_csharp_di_scope_lifetime.py：用真 .NET 9/10 編譯、執行、機器核對輸出。無 NuGet 外部套件，離線空來源，CI 無 SDK 必須 fail；本機無 SDK 不稱測過。交 GitHub 既有 agent-ci.yml 的 unittest discover；待 exact SHA、原始 DOTNET-DI-LIFETIME-PASS、回歸及 B 覆驗。此時均未執行，不認列通過。真 DB、HTTP、外部通知、未知提交、真使用者資料、獨立 AI 或盲測不在範圍。
- 原生環境及原教材雙證齊、獨立覆驗後才按 TD-004 認列成熟度。本次僅補官方來源支持的工程能力，不代替原課。


## 2026-12-10｜原生驗收失敗與修正候選
- CI 48572397355 / job 149243682725（原工程 2c60060fc9d4b8be2f184aeff6ff5adb43451611）原始日誌：617 tests、2 failures；test_native_async_scope_lifetime 在 SDK/runtime 偵測失敗，尚未進入 C# 編譯；test_current_work_points_to_one_existing_brief 2 != 1。實查 Python raw regex 過度跳脫，受控字串重現 old False/False、fixed True/True；改同現有 interface 測試的 literal dot 匹配並新增 6 個判斷斷言（配對、回退、不配對、錯 runtime、錯版本、假名稱）。CI 無原生 SDK 仍 fail；六組原生工程驗收完全保留，尚待新 SHA 實際執行。
- 原主檔分為唯一優先工程交接、後續選題、暫緩／受阻任務；導航測試強制分類、唯一優先、受阻不重複、所有任務書及其連結存在，新增不合格分類反例。不把文件調整當專業能力提升。


## 2026-12-10｜原生修正實證
工程版本 82f25d027c4ee0280cf294a29be86a73b3bf35b2 / CI 48579897681 / job 149270459984：原始日誌 DOTNET-DI-LIFETIME-PASS net10.0 six assertions groups、620 項回歸及 gate_passed=true，整套 success。原 9e2f213 Chromium readiness error 在此版本回歸通過，未變更瀏覽器測試，不將單次重跑成功當根因已證。原教材未得，5.4.2 L0 及獨立 QA 待驗，不重做已驗工程。下一專業切片見 [Sync/Async 讀取批次](csharp-async-read-batch.md)。
