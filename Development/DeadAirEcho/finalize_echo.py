import unreal,pathlib,json,hashlib,shutil,datetime
ROOT=pathlib.Path(r'C:\Users\ASUS\Documents\Codex\2026-11-24\new-chat-10\echo_system');E=unreal.EditorAssetLibrary
assert not unreal.EditorLevelLibrary.get_game_world(),'Stop PIE first'
try:unreal.unregister_slate_post_tick_callback(ECHO_MONITOR_HANDLE)
except:pass
# Callbacks created by an executed file have their own module globals. Remove the
# known handle through its saved function globals when present, too.
for fnname in ['echo_monitor']:
 try:
  fn=globals()[fnname];unreal.unregister_slate_post_tick_callback(fn.__globals__['ECHO_MONITOR_HANDLE'])
 except:pass
bp=E.load_asset('/Game/Blueprints/UI/BP_DeadAirHUD_Echo');defs=json.loads((ROOT/'new_variables.json').read_text(encoding='utf-8'))
for n in defs:unreal.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(bp,n,False)
unreal.BlueprintEditorLibrary.compile_blueprint(bp);c=unreal.get_default_object(bp.generated_class())
for n,d in defs.items():
 if d['default'] is not None:c.set_editor_property(n,d['default'])
assert E.save_loaded_asset(bp,False)
gm=E.load_asset('/Game/Blueprints/UI/GM_DeadAir_Echo');assert unreal.get_default_object(gm.generated_class()).get_editor_property('hud_class')==bp.generated_class();assert E.save_loaded_asset(gm,False)
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world();assert w.get_world_settings().get_editor_property('default_game_mode')==gm.generated_class();assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
mat=E.load_asset('/Game/UI/DeadAir/Echo/M_EchoExploration');assert E.save_loaded_asset(mat,False)
raw=json.loads((ROOT/'live_echo.json').read_text(encoding='utf-8'));ss=raw['samples'];checks=[]
def ck(n,v):checks.append({'name':n,'pass':bool(v)})
ck('dynamic_material_created',raw['current']['material_valid'])
ck('native_R_pulse',max(x['EchoCount'] for x in ss)>=3)
ck('discovery_cue',max(x['EchoFoundCount'] for x in ss)>=3)
ck('eye_blink_states',set([0,1,2,3]).issubset({x['EchoFrame'] for x in ss}))
ck('echo_origin_moves_with_player',len({round(x['EchoX0'],1) for x in ss if x['EchoCount']>0})>=2)
ck('player_type_ticks',max(x['TypeCount'] for x in ss)>0)
changes=[(a,b) for a,b in zip(ss,ss[1:]) if b['TypeCount']>a['TypeCount']]
ck('type_ticks_only_Turner',all(b['DialogueNode'] in [1,2,3] and b['DialogueActive'] for a,b in changes))
starts=[];last=0
for x in ss:
 if x['EchoCount']>last:starts.append(x['EchoAt']);last=x['EchoCount']
ck('two_second_cooldown',all(b-a>=1.99 for a,b in zip(starts,starts[1:])))
ck('Morse_still_enters',any(x['Phase']==2 for x in ss))
ck('echo_not_during_Morse',len({x['EchoCount'] for x in ss if x['Phase'] in [1,2,3,7,8]})==1)
assert all(x['pass'] for x in checks),str([x for x in checks if not x['pass']])
P=pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
unchanged={}
for rel in ['Content/Blueprints/UI/BP_DeadAirHUD_Dialogue.uasset','Content/Blueprints/UI/GM_DeadAir_Dialogue.uasset']:
 unchanged[rel]=hashlib.sha256((ROOT/'backup_before_echo'/rel).read_bytes()).hexdigest()==hashlib.sha256((P/rel).read_bytes()).hexdigest()
assert all(unchanged.values())
report={'date':'2026-11-25','stage':'saved_and_PIE_validated','checks':checks,'previous_dialogue_assets_unchanged':unchanged,'assets':{'hud':bp.get_path_name(),'game_mode':gm.get_path_name(),'material':mat.get_path_name(),'map':w.get_path_name()},'visual_checks':['Native R pressed: near-black idle exploration, radial reveal from player, then fade back to darkness.','Moved player through original Pawn AddMovementInput, pressed R again; visible circle origin follows player.','Original dialogue and E/F Morse entry displayed in real PIE.'],'limits':['Audio event triggering and spatial attenuation configuration verified; no claim of independently listening to speaker mix.','Current lobby room bounds and full-object reveal regions are authored for this lobby. This is not a general-purpose collision-aware visibility system for future rooms; new walls/doors require their own occlusion authoring.','The glove is animated in the HUD badge; the player sprite hand and existing cursor art have not been repainted.','Forward/back gaze frames are imported; current animation uses idle blink and wide pulse eye.'],'test_flags_restored':True,'saved_defaults':{'DialoguePlayed':c.get_editor_property('DialoguePlayed'),'EchoCount':c.get_editor_property('EchoCount'),'TypeCount':c.get_editor_property('TypeCount')}}
(ROOT/'test_results_echo.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
readme='''# 最後的頻率：回聲手套與玩家打字聲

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
'''
(ROOT/'README_修改紀錄.md').write_text(readme,encoding='utf-8')
(ROOT/'START_HERE.md').write_text('# 接續回聲手套\n\n請先讀 README_修改紀錄.md 與 test_results_echo.json。Map_Lobby 使用 GM_DeadAir_Echo / BP_DeadAirHUD_Echo。\n',encoding='utf-8')
dest=P/'Development'/'DeadAirEcho';dest.mkdir(parents=True,exist_ok=True)
for p in ROOT.iterdir():
 if p.is_file() and p.name!='test_command.json':shutil.copy2(p,dest/p.name)
assert unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
dirtyA=unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages();dirtyM=unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
assert not dirtyA and not dirtyM,(dirtyA,dirtyM)
receipt={'saved':True,'dirty_content_count':len(dirtyA),'dirty_map_count':len(dirtyM),'checks_passed':len(checks),'time_local':datetime.datetime.now().isoformat(),'files':[]}
for rel in ['Content/Blueprints/UI/BP_DeadAirHUD_Echo.uasset','Content/Blueprints/UI/GM_DeadAir_Echo.uasset','Content/UI/DeadAir/Echo/M_EchoExploration.uasset','Content/Maps/Map_Lobby.umap']:
 p=P/rel;assert p.exists() and p.stat().st_size>0;receipt['files'].append({'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(ROOT/'save_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');shutil.copy2(ROOT/'save_receipt.json',dest/'save_receipt.json')
unreal.log('ECHO_FINAL_SAVE_VERIFIED '+json.dumps({'checks':len(checks),'dirty_assets':0,'dirty_maps':0}))
