import unreal,pathlib,json
ROOT=pathlib.Path(r'C:\Users\ASUS\Documents\Codex\2026-11-24\new-chat-10\dialogue_scene');E=unreal.EditorAssetLibrary
bp=E.load_asset('/Game/Blueprints/UI/BP_DeadAirHUD_Dialogue')
defs=json.loads((ROOT/'new_variables.json').read_text(encoding='utf-8'))
for n,d in defs.items():
 try:unreal.get_default_object(bp.generated_class()).get_editor_property(n)
 except:
  typ=d['type'];pin=unreal.BlueprintEditorLibrary.get_object_reference_type(unreal.load_class(None,typ[7:])) if typ.startswith('object:') else unreal.BlueprintEditorLibrary.get_basic_type_by_name(typ)
  assert unreal.BlueprintEditorLibrary.add_member_variable(bp,n,pin)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
c=unreal.get_default_object(bp.generated_class())
for n,d in defs.items():
 if d['default'] is not None:c.set_editor_property(n,d['default'])
assert E.save_loaded_asset(bp,False)
p='/Game/Blueprints/UI/GM_DeadAir_Dialogue'
gm=E.load_asset(p) if E.does_asset_exist(p) else E.duplicate_asset('/Game/Blueprints/UI/GM_DeadAir_V3',p)
unreal.get_default_object(gm.generated_class()).set_editor_property('hud_class',bp.generated_class());assert E.save_loaded_asset(gm,False)
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world();assert w.get_path_name().startswith('/Game/Maps/Map_Lobby.')
w.get_world_settings().set_editor_property('default_game_mode',gm.generated_class());assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
(ROOT/'activation_result.json').write_text(json.dumps({'hud':bp.get_path_name(),'game_mode':gm.get_path_name(),'map':w.get_path_name()}),encoding='utf-8')
unreal.log('DIALOGUE_ACTIVATED')
