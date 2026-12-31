import unreal,pathlib,json,shutil
ROOT=pathlib.Path(r'C:\Users\ASUS\Documents\Codex\2026-11-24\new-chat-10\dead_air_v3')
PROJECT=pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
SOURCE=PROJECT.parent
E=unreal.EditorAssetLibrary;T=unreal.AssetToolsHelpers.get_asset_tools()
if not (PROJECT/'dddduck.uproject').exists():raise RuntimeError('Wrong project')
if unreal.EditorLevelLibrary.get_game_world():raise RuntimeError('Stop PIE first')
for rel in ['Content/Maps/Map_Lobby.umap','Content/Blueprints/UI/BP_DeadAirHUD_V2.uasset','Content/Blueprints/UI/GM_DeadAir_V2.uasset','Content/Blueprints/BP_Player.uasset']:
 src=PROJECT/rel;dst=ROOT/'backup_v2'/rel
 dst.parent.mkdir(parents=True,exist_ok=True)
 if src.exists() and not dst.exists():shutil.copy2(src,dst)
tasks=[]
textures=['GAIN','FADER','MORSE','T_MainMenu_BG','T_DeadAir_Logo','T_EchoGlove_CursorSheet','T_Suspect_CardFrameSheet','T_Accusation_Fail_BG']
for name in textures:
 path=SOURCE/'介面素材'/(name+'.png')
 if not path.exists():raise RuntimeError('Missing '+str(path))
 task=unreal.AssetImportTask();task.filename=str(path);task.destination_path='/Game/UI/DeadAir/V3/Textures';task.destination_name=name;task.automated=True;task.save=True;tasks.append(task)
for path in (SOURCE/'DeadAir_SFX_and_EndCredits_12_WAV').glob('*.wav'):
 task=unreal.AssetImportTask();task.filename=str(path);task.destination_path='/Game/UI/DeadAir/Audio/V3';task.destination_name=path.stem;task.automated=True;task.save=True;tasks.append(task)
if len(tasks)!=20:raise RuntimeError('Expected 8 textures and 12 WAVs, got '+str(len(tasks)))
T.import_asset_tasks(tasks)
for name in textures:
 tex=E.load_asset('/Game/UI/DeadAir/V3/Textures/'+name)
 for k,v in {'filter':unreal.TextureFilter.TF_NEAREST,'lod_group':unreal.TextureGroup.TEXTUREGROUP_UI,'mip_gen_settings':unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,'compression_settings':unreal.TextureCompressionSettings.TC_EDITOR_ICON}.items():tex.set_editor_property(k,v)
 E.save_loaded_asset(tex)
music=E.load_asset('/Game/UI/DeadAir/Audio/V3/BGM_EndCredits')
music.set_editor_property('looping',False);music.set_editor_property('virtualization_mode',unreal.VirtualizationMode.PLAY_WHEN_SILENT);E.save_loaded_asset(music)
path='/Game/Blueprints/UI/BP_DeadAirHUD_V3'
if E.does_asset_exist(path):hud=E.load_asset(path)
else:
 f=unreal.BlueprintFactory();f.set_editor_property('parent_class',unreal.HUD)
 hud=T.create_asset('BP_DeadAirHUD_V3','/Game/Blueprints/UI',unreal.Blueprint,f)
unreal.BlueprintEditorLibrary.compile_blueprint(hud)
defs=json.loads((ROOT/'ui_variables.json').read_text(encoding='utf-8'))
for n,info in defs.items():
 try:unreal.get_default_object(hud.generated_class()).get_editor_property(n);continue
 except:pass
 typ=info['type']
 pin=unreal.BlueprintEditorLibrary.get_object_reference_type(unreal.load_class(None,typ[7:])) if typ.startswith('object:') else unreal.BlueprintEditorLibrary.get_basic_type_by_name(typ)
 unreal.BlueprintEditorLibrary.add_member_variable(hud,n,pin)
unreal.BlueprintEditorLibrary.compile_blueprint(hud)
cdo=unreal.get_default_object(hud.generated_class())
for n,info in defs.items():
 if info['default'] is not None:cdo.set_editor_property(n,info['default'])
E.save_loaded_asset(hud)
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([hud])
(ROOT/'prepare_result.json').write_text(json.dumps({'stage':'assets_variables_ready','imports':len(tasks),'variables':len(defs)}),encoding='utf-8')
unreal.log('V3_PREPARED; paste dead_air_v3_graph.txt into new HUD EventGraph')
