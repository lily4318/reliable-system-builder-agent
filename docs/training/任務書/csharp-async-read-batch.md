# C# 5.4.1 Sync/Async 相關工程：獨立非同步讀取批次
2026-12-10；SOURCE_SHA 6f027977c6f0e83ae8d490ca3754e78bf86e8427；候選待原生 CI，原教材 L0。
原課 https://hackmd.io/@johnsonnote/csharp_vsc_oop_syncasync 與 /download 本次 web 皆不可取，未讀原正文/圖例；本地無 dotnet/csc/mono。依 TD-005-R2 選已證 CI .NET 10 的獨立工程；不代驗 TD-004，不重做 DI scope、RSB-B-003。
 
## 蒸餾與工程契約
Microsoft .NET 10 Task.WhenAll https://learn.microsoft.com/dotnet/api/system.threading.tasks.task.whenall?view=net-10.0 、C# async https://learn.microsoft.com/en-us/dotnet/csharp/asynchronous-programming/ ：非阻塞等待所有工作終態；結果依輸入順序、不是完成順序；任一 fault 優先於取消，WhenAll Task.Exception 可觀察多個錯誤。單次 await 拋出的例外不能代替全部 fault 診斷。呼叫取消只是合作式請求，不等於資料庫回退或停止不支援取消的工作。獨立唯讀小批次限定最多8個，先驗全部前置再啟動；用 async wrapper 把同步 throw 變成 faulted task，避免中途建 task 清單時遺棄已開始工作。直接回傳 WhenAll 保留聚合 task 狀態，不用 Result/Wait 或假裝 fail-fast。適用獨立 read，不可並行共用非 thread-safe DbContext、不可用於交易寫入/通知副作用；真正 HTTP/DB/超時與一致快照另驗。EP-09責任契約、EP-11候選實際驗收。
 
## 實作與驗收
- tests/fixtures/csharp-async-read-batch/ReadBatch.cs：實際 C# 泛型 API、合作取消、先驗範圍與全部 delegate，最多8並行，零外部套件。
- Program.cs：以受控 TCS gate 檢查反向完成仍依輸入順序、未全終態不出結果、同步/非同步雙故障均可觀察、取消不提前放行、fault 優先取消、預取消/非法批次不啟動、空批次及報表情境遷移。Reject 的超時另失敗，無 sleep 作同步。
- tests/test_csharp_async_read_batch.py：重用已驗 SDK/Runtime 配對 helper，既有 unittest discovery 真 .NET 9/10 離線 restore/build/run，CI 缺環境 fail，local 缺 SDK 明示 skip。預期六組輸出，待 exact SHA CI 原始 log DOTNET-ASYNC-READ-BATCH-PASS。未執行不宣稱通過；同一 Agent 開發/測例，非獨立 QA。只有真來源、原生測試、獨立驗收、陌生遷移等原門檻達成才改教材矩陣。

## 2026-12-11 原生工程驗收交接（RSB-A）
- 工程版本 `5583e550fdd72c502b2dc93cf4139b6120f9c276`，CI [48582106415 / job 149278548235](https://github.com/lily4318/reliable-system-builder-agent/actions/runs/48582106415/job/149278548235) completed/success。原始 log UTC 2026-12-10 15:35:54 `DOTNET-ASYNC-READ-BATCH-PASS net10.0 six assertion groups`；15:40:57 `Ran 621 tests in 318.946s`；15:41:12 `gate_passed: true`。既有工程原生驗收通過，不是本輪新增程式或獨立 QA。
- 原教材仍 L0；B 待同版獨立覆驗，真 HTTP/DB 與陌生遷移待驗。下一步選獨立 P1 切片（優先資料庫主鍵/型別或 C# 泛型），先核來源與原生環境；不重跑已通過 Async 測試作新成果。
