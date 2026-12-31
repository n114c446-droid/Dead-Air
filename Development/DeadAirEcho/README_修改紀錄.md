# 最後的頻率：回聲手套與玩家打字聲

更新：2026-11-25（台灣時間）。回聲 HUD 已編譯、套用 Map_Lobby、完成 PIE 檢查並儲存。

## 開始遊玩

Map_Lobby → Play → 開始調查 → Carrier 開場對話 → 探索。
探索時 R 發出回聲；仍可 A/D 移動、靠近機台 E、F 開始摩斯。
探索視窗幾乎全黑，主角附近保留微弱輪廓。回聲從按下時的主角位置擴散：1.2 秒、250 世界單位；掃到後停留1.5秒，再1秒淡出。2秒冷卻，不扣生命。
同時保留最近三次回聲，避免第二次脈衝把前次尚未淡完的畫面切掉。
左下暗藍Q版手套會不規則眨眼，發動時睜大，並顯示回聲準備／恢復中。

## 對話打字聲

只有 Turner 三個回話逐字顯示，觸發 SFX_Dialogue_TypeTick；以中文文字計算、略過空白與標點，間隔至少0.055秒。點擊補完文字或換句即停止後續觸發。
NPC 句子完整顯示，保留配音；選項與 NPC 都不加打字聲。

## 資產

- /Game/Blueprints/UI/BP_DeadAirHUD_Echo：保留原生對話流程，繼承並呼叫 V3 DrawHUD。
- /Game/Blueprints/UI/GM_DeadAir_Echo：沿用原角色、控制器，只換HUD。
- /Game/UI/DeadAir/Echo/M_EchoExploration：UI材質、實際探索RenderTarget、世界座標回聲遮罩。
- /Game/UI/DeadAir/Echo/Textures：兩張使用者提供圖片。
- /Game/UI/DeadAir/Echo/Audio：三個使用者提供音效。
- ATT_EchoFound：物件位置的空間提示；聽覺位置附著原角色。

## 測試與界線

原生 R 輸入、連按冷卻、來源位置隨主角移動、眼睛四個動畫狀態、物件提示、只有玩家回話增加打字聲計數、E/F摩斯示範均已檢查。
動態黑暗/顯現/淡出已看實際 PIE 畫面；移動回歸使用原 Pawn AddMovementInput 合成輸入，沒有重寫 BP_Player。
音效觸發與位置設定已檢查，未宣稱已由喇叭獨立聽辨混音。
目前回聲以本大廳的房間邊界及物件區域製作；收音機、桌子與櫃台按物件區域完整顯示。未做新房間／任意牆壁的通用遮擋求解器，新增關門或隔間時要擴充遮擋資料。
本次手套動畫顯示於HUD狀態圖示；未重新繪製主角sprite手部或原滑鼠游標。左右看圖格已匯入，目前動畫使用睜眼／半閉／閉眼／發動。
原 V3、前一版 Dialogue HUD 與 GM 保留。測試預設已還原；不把測試路線、次數或位移寫進開局。

## 接續

先讀 test_results_echo.json。build_echo.py + echo_nodes.py產生原生藍圖；echo_shader.hlsl是材質程式；prepare_echo.py、activate_echo.py與finalize_echo.py供編輯器作業。
備份在 backup_before_echo。後續可做 Carrier 帶領找人教學、更多可調查物件的回聲提示及跨房間遮擋。
