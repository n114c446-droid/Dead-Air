import unreal,pathlib,json,shutil
ROOT=pathlib.Path(r'C:\Users\ASUS\Documents\Codex\2026-11-24\new-chat-10\echo_system')
E=unreal.EditorAssetLibrary;T=unreal.AssetToolsHelpers.get_asset_tools();M=unreal.MaterialEditingLibrary
P=pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()));S=P.parent
assert not unreal.EditorLevelLibrary.get_game_world()
assert unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
for rel in ['Content/Maps/Map_Lobby.umap','Content/Blueprints/UI/BP_DeadAirHUD_Dialogue.uasset','Content/Blueprints/UI/GM_DeadAir_Dialogue.uasset']:
 src=P/rel;dst=ROOT/'backup_before_echo'/rel;dst.parent.mkdir(parents=True,exist_ok=True)
 if src.exists() and not dst.exists():shutil.copy2(src,dst)
tasks=[]
for n in ['T_EchoGlove_EyeSheet','T_EchoPulse_Ring']:
 t=unreal.AssetImportTask();t.filename=str(S/'介面素材'/'回聲手套'/(n+'.png'));t.destination_path='/Game/UI/DeadAir/Echo/Textures';t.destination_name=n;t.automated=True;t.save=True;tasks.append(t)
for n in ['SFX_Dialogue_TypeTick','SFX_EchoGlove_Pulse','SFX_EchoGlove_Found']:
 t=unreal.AssetImportTask();t.filename=str(S/'DeadAir_3_New_SFX'/(n+'.wav'));t.destination_path='/Game/UI/DeadAir/Echo/Audio';t.destination_name=n;t.automated=True;t.save=True;tasks.append(t)
T.import_asset_tasks(tasks)
for n in ['T_EchoGlove_EyeSheet','T_EchoPulse_Ring']:
 a=E.load_asset('/Game/UI/DeadAir/Echo/Textures/'+n)
 for k,v in {'filter':unreal.TextureFilter.TF_NEAREST,'lod_group':unreal.TextureGroup.TEXTUREGROUP_UI,'mip_gen_settings':unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,'compression_settings':unreal.TextureCompressionSettings.TC_EDITOR_ICON}.items():a.set_editor_property(k,v)
 E.save_loaded_asset(a)
path='/Game/UI/DeadAir/Echo/M_EchoExploration'
mat=E.load_asset(path) if E.does_asset_exist(path) else T.create_asset('M_EchoExploration','/Game/UI/DeadAir/Echo',unreal.Material,unreal.MaterialFactoryNew())
M.delete_all_material_expressions(mat)
mat.set_editor_property('material_domain',unreal.MaterialDomain.MD_UI);mat.set_editor_property('blend_mode',unreal.BlendMode.BLEND_OPAQUE)
uv=M.create_material_expression(mat,unreal.MaterialExpressionTextureCoordinate,-1000,0)
scene=M.create_material_expression(mat,unreal.MaterialExpressionTextureSampleParameter2D,-800,0);scene.set_editor_property('parameter_name','Scene');scene.set_editor_property('texture',E.load_asset('/Game/UI/DeadAir/RenderTargets/RT_Exploration'));M.connect_material_expressions(uv,'',scene,'UVs')
scene.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
ring=M.create_material_expression(mat,unreal.MaterialExpressionTextureObjectParameter,-800,300);ring.set_editor_property('parameter_name','Ring');ring.set_editor_property('texture',E.load_asset('/Game/UI/DeadAir/Echo/Textures/T_EchoPulse_Ring'))
custom=M.create_material_expression(mat,unreal.MaterialExpressionCustom,0,0);custom.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT3)
params={}
for i,(n,v) in enumerate({'Camera':(0,48,400,118.5185),'Player':(-40,40,0,0),'Pulse0':(0,0,-1000,0),'Pulse1':(0,0,-1000,0),'Pulse2':(0,0,-1000,0),'Settings':(250,1.2,1.5,1.0),'Room':(-180,180,-2,145)}.items()):
 e=M.create_material_expression(mat,unreal.MaterialExpressionVectorParameter,-600,450+i*170);e.set_editor_property('parameter_name',n);e.set_editor_property('default_value',unreal.LinearColor(*v));params[n]=e
tm=M.create_material_expression(mat,unreal.MaterialExpressionScalarParameter,-600,1600);tm.set_editor_property('parameter_name','Now');tm.set_editor_property('default_value',0)
inputs=[]
for n in ['UV','SceneColor','Ring']+list(params)+['Now']:
 x=unreal.CustomInput();x.set_editor_property('input_name',n);inputs.append(x)
custom.set_editor_property('inputs',inputs)
custom.set_editor_property('code',(ROOT/'echo_shader.hlsl').read_text(encoding='utf-8'))
assert M.connect_material_expressions(uv,'',custom,'UV')
assert M.connect_material_expressions(scene,'RGB',custom,'SceneColor')
assert M.connect_material_expressions(ring,'',custom,'Ring')
rt=E.load_asset('/Game/UI/DeadAir/RenderTargets/RT_Exploration')
params['Camera'].set_editor_property('default_value',unreal.LinearColor(0,48,400,400*rt.get_editor_property('size_y')/rt.get_editor_property('size_x')))
for n,e in params.items():assert M.connect_material_expressions(e,'',custom,n),n
M.connect_material_expressions(tm,'',custom,'Now')
assert M.connect_material_property(custom,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
M.recompile_material(mat);E.save_loaded_asset(mat)
ap='/Game/UI/DeadAir/Echo/ATT_EchoFound'
att=E.load_asset(ap) if E.does_asset_exist(ap) else T.create_asset('ATT_EchoFound','/Game/UI/DeadAir/Echo',unreal.SoundAttenuation,unreal.SoundAttenuationFactory())
settings=att.get_editor_property('attenuation');settings.set_editor_property('spatialize',True);settings.set_editor_property('attenuate',True);settings.set_editor_property('attenuation_shape_extents',unreal.Vector(40,0,0));settings.set_editor_property('falloff_distance',650);att.set_editor_property('attenuation',settings);E.save_loaded_asset(att)
path='/Game/Blueprints/UI/BP_DeadAirHUD_Echo'
bp=E.load_asset(path) if E.does_asset_exist(path) else None
if not bp:
 f=unreal.BlueprintFactory();f.set_editor_property('parent_class',E.load_asset('/Game/Blueprints/UI/BP_DeadAirHUD_V3').generated_class());bp=T.create_asset('BP_DeadAirHUD_Echo','/Game/Blueprints/UI',unreal.Blueprint,f)
defs=json.loads((ROOT/'new_variables.json').read_text(encoding='utf-8'))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
for n,d in defs.items():
 try:unreal.get_default_object(bp.generated_class()).get_editor_property(n);continue
 except:pass
 typ=d['type'];pin=unreal.BlueprintEditorLibrary.get_object_reference_type(unreal.load_class(None,typ[7:])) if typ.startswith('object:') else unreal.BlueprintEditorLibrary.get_basic_type_by_name(typ)
 assert unreal.BlueprintEditorLibrary.add_member_variable(bp,n,pin),n
unreal.BlueprintEditorLibrary.compile_blueprint(bp);c=unreal.get_default_object(bp.generated_class())
for n,d in defs.items():
 if d['default'] is not None:c.set_editor_property(n,d['default'])
E.save_loaded_asset(bp);unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([bp])
(ROOT/'prepare_result.json').write_text(json.dumps({'stage':'ready_for_graph','imports':5,'hud':bp.get_path_name()}),encoding='utf-8')
