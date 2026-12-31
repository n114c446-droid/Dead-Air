import unreal,json,pathlib,shutil,hashlib
ROOT=pathlib.Path(r'C:\Users\ASUS\Documents\Codex\2026-11-24\new-chat-10\dialogue_scene');E=unreal.EditorAssetLibrary
assert not unreal.EditorLevelLibrary.get_game_world(),'Stop PIE before finalizing'
for key in ['DIALOGUE_MONITOR_HANDLE','DIALOGUE_MOVE_HANDLE']:
 try:unreal.unregister_slate_post_tick_callback(globals()[key])
 except:pass
bp=E.load_asset('/Game/Blueprints/UI/BP_DeadAirHUD_Dialogue')
defs=json.loads((ROOT/'new_variables.json').read_text(encoding='utf-8'))
for n in defs:unreal.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(bp,n,False)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
c=unreal.get_default_object(bp.generated_class())
for n,d in defs.items():
 if d['default'] is not None:c.set_editor_property(n,d['default'])
assert E.save_loaded_asset(bp,False)
gm=E.load_asset('/Game/Blueprints/UI/GM_DeadAir_Dialogue');assert unreal.get_default_object(gm.generated_class()).get_editor_property('hud_class')==bp.generated_class();assert E.save_loaded_asset(gm,False)
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world();assert w.get_world_settings().get_editor_property('default_game_mode')==gm.generated_class()
assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
raw=json.loads((ROOT/'live_monitor.json').read_text(encoding='utf-8'));ss=raw['samples']
checks=[]
def ck(n,v):checks.append({'name':n,'pass':bool(v)})
for i in range(3):
 ck('branch_'+str(i+1)+'_player_line',any(x['DialogueChoice']==i and x['DialogueNode']==i+1 for x in ss))
 ck('branch_'+str(i+1)+'_friend_reply',any(x['DialogueChoice']==i and x['DialogueNode']==i+4 and x['voice_playing'] for x in ss))
 ck('branch_'+str(i+1)+'_glove_bridge',any(x['DialogueChoice']==i and x['DialogueNode']==7 and x['voice_playing'] for x in ss))
 ck('branch_'+str(i+1)+'_returns_exploration',any(x['DialogueChoice']==i and x['ScreenMode']==1 and not x['DialogueActive'] and not x['movement_ignored'] for x in ss))
ck('dialogue_locks_movement',all(x['movement_ignored'] for x in ss if x['DialogueActive'] and x['Clock']-x['DialogueAt']>.2))
ck('music_ducking',any(x['DialogueActive'] and abs(x['LobbyVolume']-.1)<.001 for x in ss))
ck('music_restored',not raw['current']['DialogueActive'] and abs(raw['current']['LobbyVolume']-.375)<.001)
move=json.loads((ROOT/'movement_result.json').read_text(encoding='utf-8'));ck('original_pawn_native_movement',move.get('pass',False))
move['method_note']='Successful run waited for actual dialogue completion, then injected original Pawn AddMovementInput only; the legacy method label says setup but no dialogue state was mutated.'
assert all(x['pass'] for x in checks),str([x for x in checks if not x['pass']])
project=pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
unchanged={}
for rel in ['Content/Blueprints/UI/GM_DeadAir_V3.uasset','Content/Blueprints/UI/BP_DeadAirHUD_V3.uasset']:
 orig=ROOT/'backup_before_dialogue'/rel
 unchanged[rel]=hashlib.sha256(orig.read_bytes()).hexdigest()==hashlib.sha256((project/rel).read_bytes()).hexdigest()
report={'date':'2026-11-25','stage':'compiled_saved_PIE_verified','checks':checks,'movement':move,'parent_assets_unchanged':unchanged,'audio_imports':json.loads((ROOT/'audio_durations.json').read_text(encoding='utf-8')),'assets':{'hud':bp.get_path_name(),'game_mode':gm.get_path_name(),'map':w.get_path_name()},'verification_limits':['UI/native Blueprint state and audio component playback verified; no independent listening or word-for-word transcription of supplied MP3s. English subtitles are translations of the supplied Chinese filenames and approved dialogue.','Existing lobby BGM used; no separate crowd ambience supplied. Arrival paper uses existing soft paper SFX, not a newly recorded crumple loop.','Movement check invokes original Pawn AddMovementInput with synthetic movement input after actual UI dialogue completion. Dialogue unlock also verified through three actual UI playthroughs.'],'temporary_callbacks_removed':True}
(ROOT/'test_results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
readme='''# 最後的頻率：好友開場對話第一場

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
'''
(ROOT/'README_修改紀錄.md').write_text(readme,encoding='utf-8')
(ROOT/'START_HERE.md').write_text('# 接續好友開場對話\n\n請先讀 README_修改紀錄.md 與 test_results.json。正式 HUD：BP_DeadAirHUD_Dialogue，GameMode：GM_DeadAir_Dialogue。\nV3 是父層，勿以舊版事件圖覆蓋。\n',encoding='utf-8')
dest=project/'Development'/'DeadAirDialogue';dest.mkdir(parents=True,exist_ok=True)
for p in ROOT.iterdir():
 if p.is_file():shutil.copy2(p,dest/p.name)
assert all(unchanged.values()),'Unexpected parent change'
unreal.log('DIALOGUE_FINAL_SAVED '+json.dumps({'checks_passed':len(checks),'parent_assets_unchanged':unchanged}))
