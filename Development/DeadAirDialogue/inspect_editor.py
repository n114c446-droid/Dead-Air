import unreal,json,pathlib
ROOT=pathlib.Path(r'C:\Users\ASUS\Documents\Codex\2026-11-24\new-chat-10\dialogue_scene')
E=unreal.EditorAssetLibrary
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
b=E.load_asset('/Game/Blueprints/UI/BP_DeadAirHUD_V3')
c=unreal.get_default_object(b.generated_class())
report={'world':w.get_path_name(),'game_mode':str(w.get_world_settings().get_editor_property('default_game_mode')),'hud':b.get_path_name(),'pie':bool(unreal.EditorLevelLibrary.get_game_world()),'fields':{}}
for k in ['ScreenMode','Clock','Controller','Player','ScaleX','ScaleY','MovementLocked','LobbyMusic','Muted']:
 try: report['fields'][k]=str(c.get_editor_property(k))
 except Exception as e: report['fields'][k]=str(e)
report['saved_dirty']=unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
(ROOT/'editor_inspection.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
unreal.log('DIALOGUE_INSPECTION_DONE')
