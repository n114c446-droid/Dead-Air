import unreal,pathlib,json
ROOT=pathlib.Path(r'C:\Users\ASUS\Documents\Codex\2026-11-24\new-chat-10\dead_air_v3')
E=unreal.EditorAssetLibrary
hud=E.load_asset('/Game/Blueprints/UI/BP_DeadAirHUD_V3')
# Run only after the Compile button has been observed green in the editor.
unreal.BlueprintEditorLibrary.compile_blueprint(hud)
cdo=unreal.get_default_object(hud.generated_class())
for n,d in json.loads((ROOT/'ui_variables.json').read_text(encoding='utf-8')).items():
 if d['default'] is not None:cdo.set_editor_property(n,d['default'])
E.save_loaded_asset(hud)
path='/Game/Blueprints/UI/GM_DeadAir_V3'
gm=E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset('/Game/Blueprints/UI/GM_DeadAir_V2',path)
gmcdo=unreal.get_default_object(gm.generated_class())
gmcdo.set_editor_property('hud_class',hud.generated_class())
pcpath='/Game/Blueprints/UI/BP_DeadAirPC_V3'
if E.does_asset_exist(pcpath):pcbp=E.load_asset(pcpath)
else:
 f=unreal.BlueprintFactory();f.set_editor_property('parent_class',gmcdo.get_editor_property('player_controller_class'))
 pcbp=unreal.AssetToolsHelpers.get_asset_tools().create_asset('BP_DeadAirPC_V3','/Game/Blueprints/UI',unreal.Blueprint,f)
unreal.BlueprintEditorLibrary.compile_blueprint(pcbp)
pccdo=unreal.get_default_object(pcbp.generated_class())
pccdo.set_editor_property('default_mouse_cursor',unreal.MouseCursor.NONE)
pccdo.set_editor_property('current_mouse_cursor',unreal.MouseCursor.NONE)
pccdo.set_editor_property('show_mouse_cursor',True)
E.save_loaded_asset(pcbp,False)
gmcdo.set_editor_property('player_controller_class',pcbp.generated_class());E.save_loaded_asset(gm,False)
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert w.get_path_name().startswith('/Game/Maps/Map_Lobby.')
w.get_world_settings().set_editor_property('default_game_mode',gm.generated_class())
assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
(ROOT/'activation_result.json').write_text(json.dumps({'stage':'activated_needs_tests','hud':hud.get_path_name(),'game_mode':gm.get_path_name()}),encoding='utf-8')
unreal.log('V3_ACTIVATED')
