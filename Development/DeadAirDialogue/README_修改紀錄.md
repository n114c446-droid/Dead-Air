# 最後的頻率：好友開場對話第一場

更新：2026-11-25（台灣時間）。已編譯、套用 Map_Lobby、完成 PIE 測試並儲存。

## 遊玩方式

在 Map_Lobby 按 Play → 主選單「開始調查」→ Carrier 開場對話。
立繪置中；底部中文、英文字幕與中英文姓名分別置中。
點擊／空白鍵：先補完文字，再前進一句；選項可滑鼠點選或按 1／2／3。
選一個回應後，播放對應好友回答，再接「手套還能用吧？」。
最後繼續會回到原有三視窗探索；左上可返回主選單，再次開始會重播對話並重新開局。

## 已加入

- 三張使用者提供圖片、五段好友 MP3（直接以 UE SoundFactory 匯入）。
- 緊張／放鬆表情、0.65 秒淡入、進場兩次地毯腳步與輕紙聲。
- 選項滑入與翻紙聲、選項確認聲；對談時大廳 BGM 降至 0.10，結束恢復原 0.375。
- 對談時鎖住移動；切句停止前句語音，避免重疊。
- 保留既有 V3 主選單、移動、動畫、翻轉、三視窗、摩斯節奏與隨機案件。

## 資產與來源

- `/Game/Blueprints/UI/BP_DeadAirHUD_Dialogue`：繼承 BP_DeadAirHUD_V3，呼叫父層 DrawHUD；新對話為原生可編輯 Blueprint，不依賴執行時 Python。
- `/Game/Blueprints/UI/GM_DeadAir_Dialogue`：沿用 V3 的角色與控制器，只換 HUD。
- `/Game/UI/DeadAir/Dialogue/Textures` 與 `/Game/UI/DeadAir/Dialogue/Audio`。
- Map_Lobby 的 GameMode 指定為 GM_DeadAir_Dialogue；V3 原 HUD 與 GameMode 保留。
- 人名：伊萊亞斯・特納 Elias Turner；艾德溫・卡里爾 Edwin Carrier。

## 驗證與界線

三個分支均以真實遊戲視窗按鍵／點擊走完，包含主角台詞、好友回應、手套銜接與恢復探索。
已檢查中文英文置中、最長台詞不溢出、表情切換、播放元件與背景音量恢復。
移動回歸測試在實際完成對話後，以合成移動輸入呼叫原 Pawn AddMovementInput；沒有改寫 BP_Player。
未宣稱已由喇叭獨立聽辨配音或逐字轉錄 MP3；英文字幕以核定台詞／中文檔名翻譯，若音檔用詞不同可再校正。
目前使用既有大廳 BGM；沒有額外提供或生成賓客交談底噪。紙張聲暫用既有紙張音效。
本次只做第一場，尚未製作後續回聲手套互動教學或三名嫌疑人的開場對話。

## 檔案

`build_scene.py` 產生事件圖與變數；`dialogue_lines.json` 是中英台詞來源；`audio_durations.json` 記錄五段語音時長。
`test_results.json`、`live_monitor.json`、`movement_result.json` 保留實測紀錄。原地圖與 V3 HUD／GM 備份位於 `backup_before_dialogue`。
最終已移除測試 callback；沒有把已完成對話、指定案件或測試位移寫入正式預設。
