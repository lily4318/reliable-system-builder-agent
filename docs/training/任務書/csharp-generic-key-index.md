# C# 5.3.16 泛型｜型別安全唯一鍵索引
2026-12-11；A 手動立即執行（inline，本對話非無人值守排程）。SOURCE_SHA 3cc991e6c677a66bc4bf89e647c56d2a042e5ac5。原教材 L0。
原課 https://hackmd.io/@johnsonnote/csharp_vsc_oop_generics 本次 web 不可取得，未讀原文/圖/範例；正式教材前置仍待核，依 TD-005-R2 做獨立工程，不代驗 TD-004。既有 Interface L3 與 Async 泛型工程可重用概念，非本章驗收。
 
## 原理與取捨
來源 https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/types/generics 及 https://learn.microsoft.com/en-us/dotnet/api/system.collections.generic.dictionary-2.tryadd 、https://learn.microsoft.com/en-us/dotnet/api/system.collections.generic.dictionary-2.trygetvalue 。泛型讓型別錯配在編譯期受檢查，不以 object/cast 掩蓋。notnull 約束不等同執行期防 null；TryAdd 不覆寫舊值，TryGetValue 的 bool 才是存在性，out default 不能代替。比較器統一建構與查找身份，呼叫端須提供穩定、符合 equality/hash 契約的比較器及純有效鍵 predicate。合成研究報名以字串代碼為鍵，轉移練習以整數鍵與 nullable 值。建構於局部字典，重複/非法鍵拒絕整個建構，不暴露部分索引；不改原來源集合。僅記憶體小批量唯讀關聯快照，不深複製值、不驗 DB 唯一性/交易/權限、不承諾任意可變鍵或 comparer/predicate 執行緒安全，不適用無界不可信 enumerable。原研究資料字典仍需使用者確認。
 
## 產物及驗收
- tests/fixtures/csharp-generic-key-index/UniqueKeyIndex.cs：泛型鍵值、明確 comparer、兩端驗證、建構失敗不回傳物件、TryGet presence。
- tests/fixtures/csharp-generic-key-index/Program.cs：六組正反測（缺鍵/0、重複拒絕、大小寫比較器、非法/空輸入、來源集合變動與空集合、整數鍵與 null 值轉用）。
- tests/test_csharp_generic_key_index.py：沿已驗 SDK/runtime helper，offline restore/build/run；CI 缺 SDK fail，本地缺 SDK skip。實際本對話環境未找到 dotnet/csc/mono，原生測試交既有 CI，未執行不報通過。預期 DOTNET-GENERIC-KEY-INDEX-PASS 與六組輸出。開發測例不是獨立 QA。
- 2026-12-11 真實 CI [48668210998](https://github.com/lily4318/reliable-system-builder-agent/actions/runs/48668210998)，job 149586920924，commit 0e63cc68e6b20e52badbab7ba4ac142d7a08f72b：原生日誌 DOTNET-GENERIC-KEY-INDEX-PASS net10.0 six assertion groups；測項 ok；全回歸 622 tests、job success。手動工程成果，非 A 無人值守執行，也非獨立 QA；原課 L0 不變。
- 下一步：B 按需對同版比較器契約、重複鍵、缺鍵、教材限制作獨立覆驗。A 不重做此已驗工程，直接選 P1 其他未完成且可行的專業切片；原任務保留待驗。

## 2026-12-11｜下一個定時工程切片
原 B 監督紀錄已指出建構時 null key、enumerable 迭代中途拋出及 comparer/predicate 的等價契約尚未覆驗。先完成前兩項：新增 null key 建構拒絕（檢查實際例外及參數）與來源列舉先有合法資料、再拋出明確例外的測試，確認既有獨立索引不受影響；不得為使測試通過而改弱業務契約。自行讀實作和原測試決定是否另有必要修正，保持原六組；更新 tests/test_csharp_generic_key_index.py 的預期輸出及必要證據。比較器/有效鍵契約可按實證接續，不擅定使用者領域規則。原課 L0 保留。
既有 CI 48706220180 的 verify job 和 Offline unit tests step 已成功，原生 .NET fixture 在既有 CI 內有可重現入口。排程本地缺 SDK 時直接以 GitHub 候選提交觸發既有 CI，先保存真實新工程、回讀 exact blob/head，再由 B 接續核原生 log/適用回歸；不另開 workflow、服務或費用。CI 成功不代獨立 Agent 能力或原教材。此交接由使用者互動修正，不認列 A 工程成果；實際新測例尚未編寫或執行，留給定時 A 驗證。若原件已有同等有效證據，不重做，直接選下一切片。

## 2026-12-11｜立即執行 A 對照（非定時）
以 edf55b41b5237aa7157381db6232f1ddc157f25d 為基準，依實際技能目錄載入；exact CI 48743004668 成功，原生日誌六組泛型 assertion pass、634 tests。run_now 由平台回傳 inline，故本輪工程不得認列定時恢復。保留原六組，新增 null key 在一筆合法資料後拒絕（ArgumentNullException/ParamName key），以及延遲列舉在 yield 一筆後拋出同一例外實例、finally dispose、不回傳部分索引、既有索引內容不變。原 UniqueKeyIndex.cs 不動。測試 harness 精確要求八組輸出。原教材 L0，無獨立 QA 或受訓者前後測升級。新版本原生與完整 CI 待實際結果，B 依新 SHA 核原生日誌；下一個定時 A 不重做本切片，依現有 P1 選題與待驗情形繼續工程，不能把此互動提交算成自主成果。

## 2026-12-11｜定時 A：比較器與有效鍵契約
基準 03af24e098e69e764f4d6cb3ec74e551b7e2dfe8；前次八組已存在，不重做。新增第九組原生反例及正例：OrdinalIgnoreCase 與僅接受大寫的 predicate 不相容時，等價鍵查詢仍遭拒；使用相同大小寫語意的 predicate 時等價鍵可查得，非法鍵仍拒絕。這是呼叫端契約而非任意 comparer/predicate 可自動驗證的保證；不擅改領域規則。保留原八組與實作，原生 CI 待核，原課 L0 不升級。下一輪可轉 P1 其他未完成單元；B 核新 SHA 原生日誌及反例適用性。


2026-12-13｜原生 CI 覆驗：exact 724827d039b02139a3ff57a42c54ece3c74e97e1 / [CI 48750353249](https://github.com/lily4318/reliable-system-builder-agent/actions/runs/48750353249) / job 149864269439，直接讀原始日誌：DOTNET-GENERIC-KEY-INDEX-PASS net10.0 nine assertion groups，該測項 ok，Ran 634 tests in 283.195s，gate_passed true。工程開發回歸已通過；原教材 L0、獨立受訓者與獨立 QA 待驗，不阻 A 轉新工程，不重做九組。
