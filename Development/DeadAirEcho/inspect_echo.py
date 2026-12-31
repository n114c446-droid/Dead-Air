import unreal,json,pathlib
ROOT=pathlib.Path(r'C:\Users\ASUS\Documents\Codex\2026-11-24\new-chat-10\echo_system');ROOT.mkdir(exist_ok=True)
r={}
for a in unreal.EditorLevelLibrary.get_all_level_actors():
 d={'loc':str(a.get_actor_location()),'rot':str(a.get_actor_rotation()),'class':a.get_class().get_name()}
 cap=a.get_component_by_class(unreal.SceneCaptureComponent2D)
 if cap:d['capture']={k:str(cap.get_editor_property(k)) for k in ['ortho_width','projection_type','texture_target']};d['caploc']=str(cap.get_world_location());d['right']=str(cap.get_right_vector());d['up']=str(cap.get_up_vector())
 r[a.get_actor_label()]=d
(ROOT/'scene_inspection.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
