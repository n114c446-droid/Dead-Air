import unreal,pathlib,json,shutil
ROOT=pathlib.Path(r'C:\Users\ASUS\Documents\Codex\2026-11-24\new-chat-10\dialogue_scene')
PROJECT=pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
SOURCE=PROJECT.parent;E=unreal.EditorAssetLibrary;T=unreal.AssetToolsHelpers.get_asset_tools()
assert (PROJECT/'dddduck.uproject').exists()
assert not unreal.EditorLevelLibrary.get_game_world()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
for rel in ['Content/Maps/Map_Lobby.umap','Content/Blueprints/UI/GM_DeadAir_V3.uasset','Content/Blueprints/UI/BP_DeadAirHUD_V3.uasset']:
 src=PROJECT/rel;dst=ROOT/'backup_before_dialogue'/rel;dst.parent.mkdir(parents=True,exist_ok=True)
 if src.exists() and not dst.exists():shutil.copy2(src,dst)
tasks=[]
for n in ['BG_HotelLobby_Dialogue','Carrier_Nervous','Carrier_Relieved']:
 t=unreal.AssetImportTask();t.filename=str(SOURCE/'人物對談素材'/(n+'.png'));t.destination_path='/Game/UI/DeadAir/Dialogue/Textures';t.destination_name=n;t.automated=True;t.save=True;tasks.append(t)
mapping={
 'VO_Carrier_Opening':'今、今晚來的人還真多。我以為……只是個小型發表會.mp3',
 'VO_Carrier_Reply_Joke':'有那麼大聲嗎？……好吧。我不捏了.mp3',
 'VO_Carrier_Reply_Reassure':'那你別坐太遠。至少……讓我知道你在。.mp3',
 'VO_Carrier_Reply_Worry':'發明出錯，我還知道怎麼修。可是今晚這些人……我不知道他們想從我這裡拿走什麼.mp3',
 'VO_Carrier_GloveBridge':'對了，手套還能用吧？我昨晚又調整了一下.mp3',
}
for n,file in mapping.items():
 p=SOURCE/'腳色語音'/'好友'/file;assert p.exists(),str(p)
 t=unreal.AssetImportTask();t.filename=str(p);t.destination_path='/Game/UI/DeadAir/Dialogue/Audio';t.destination_name=n;t.automated=True;t.save=True;tasks.append(t)
T.import_asset_tasks(tasks)
dur={}
for n in mapping:
 a=E.load_asset('/Game/UI/DeadAir/Dialogue/Audio/'+n);assert a,n
 a.set_editor_property('looping',False);E.save_loaded_asset(a)
 dur[n]=a.get_editor_property('duration')
for n in ['BG_HotelLobby_Dialogue','Carrier_Nervous','Carrier_Relieved']:
 a=E.load_asset('/Game/UI/DeadAir/Dialogue/Textures/'+n);assert a,n
 for k,v in {'filter':unreal.TextureFilter.TF_NEAREST,'lod_group':unreal.TextureGroup.TEXTUREGROUP_UI,'mip_gen_settings':unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,'compression_settings':unreal.TextureCompressionSettings.TC_EDITOR_ICON}.items():a.set_editor_property(k,v)
 E.save_loaded_asset(a)
(ROOT/'audio_durations.json').write_text(json.dumps(dur,indent=2),encoding='utf-8')
parent=E.load_asset('/Game/Blueprints/UI/BP_DeadAirHUD_V3')
path='/Game/Blueprints/UI/BP_DeadAirHUD_Dialogue'
if E.does_asset_exist(path):bp=E.load_asset(path)
else:
 f=unreal.BlueprintFactory();f.set_editor_property('parent_class',parent.generated_class());bp=T.create_asset('BP_DeadAirHUD_Dialogue','/Game/Blueprints/UI',unreal.Blueprint,f)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
defs=json.loads((ROOT/'new_variables.json').read_text(encoding='utf-8'))
for n,d in defs.items():
 try:unreal.get_default_object(bp.generated_class()).get_editor_property(n);continue
 except:pass
 typ=d['type'];pin=unreal.BlueprintEditorLibrary.get_object_reference_type(unreal.load_class(None,typ[7:])) if typ.startswith('object:') else unreal.BlueprintEditorLibrary.get_basic_type_by_name(typ)
 assert unreal.BlueprintEditorLibrary.add_member_variable(bp,n,pin),n
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
c=unreal.get_default_object(bp.generated_class())
for n,d in defs.items():
 if d['default'] is not None:c.set_editor_property(n,d['default'])
E.save_loaded_asset(bp)
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([bp])
(ROOT/'prepare_result.json').write_text(json.dumps({'hud':bp.get_path_name(),'imports':8,'audio_durations':dur},indent=2),encoding='utf-8')
unreal.log('DIALOGUE_PREPARED')
