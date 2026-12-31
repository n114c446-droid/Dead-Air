import unreal,pathlib,json,time,traceback
ROOT=pathlib.Path(r'C:\Users\ASUS\Documents\Codex\2026-11-24\new-chat-10\echo_system');E=unreal.EditorAssetLibrary
bp=E.load_asset('/Game/Blueprints/UI/BP_DeadAirHUD_Echo')
for n in json.loads((ROOT/'new_variables.json').read_text(encoding='utf-8')):unreal.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(bp,n,True)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
ET={'samples':[],'snapshots':[],'checks':[]};ES={'last':None,'write':0,'command':None}
def echo_monitor(dt):
 try:
  w=unreal.EditorLevelLibrary.get_game_world()
  if not w:return
  pc=unreal.GameplayStatics.get_player_controller(w,0);h=pc.get_hud()
  if not h or h.get_class().get_name()!='BP_DeadAirHUD_Echo_C':return
  d={n:h.get_editor_property(n) for n in ['ScreenMode','DialogueActive','DialogueNode','DialogueFull','DialogueStage','TypeCount','EchoCount','EchoFoundCount','EchoAt','Clock','EchoFrame','EchoFoundPending','EchoLastAt','EchoX0','EchoZ0','EchoX1','EchoZ1','EchoLastSerial','CaseSerial','Phase','Muted','Clues','Lives']}
  mid=h.get_editor_property('EchoMID');d['material_valid']=bool(mid);d['player_x']=unreal.GameplayStatics.get_player_pawn(w,0).get_actor_location().x
  signature=tuple(d[n] for n in ['ScreenMode','DialogueNode','DialogueFull','TypeCount','EchoCount','EchoFoundCount','EchoFrame','Phase'])
  if signature!=ES['last']:ET['samples'].append(d.copy());ES['last']=signature
  ET['current']=d
  cp=ROOT/'test_command.json'
  if cp.exists():
   c=json.loads(cp.read_text(encoding='utf-8'))
   if c['id']!=ES['command']:
    ES['command']=c['id']
    if c['action']=='snapshot':ET['snapshots'].append(d.copy())
    if c['action']=='preview':
     t=h.get_editor_property('Clock');h.set_editor_property('EchoX0',d['player_x']);h.set_editor_property('EchoZ0',unreal.GameplayStatics.get_player_pawn(w,0).get_actor_location().z);h.set_editor_property('EchoT0',t-c.get('age',.5))
     ET['snapshots'].append({'synthetic_preview':c,'state':d.copy()})
    if c['action']=='move':ES['move_until']=time.monotonic()+c.get('seconds',.6)
    if c['action']=='rhythm_gate':
     # Existing base properties are only observed; real E/F inputs drive phase.
     pass
  if time.monotonic()<ES.get('move_until',0):unreal.GameplayStatics.get_player_pawn(w,0).add_movement_input(unreal.Vector(1,0,0),1,False)
  if time.monotonic()-ES['write']>.2:(ROOT/'live_echo.json').write_text(json.dumps(ET,ensure_ascii=False,indent=2),encoding='utf-8');ES['write']=time.monotonic()
 except:
  ET['error']=traceback.format_exc();(ROOT/'live_echo.json').write_text(json.dumps(ET),encoding='utf-8');unreal.unregister_slate_post_tick_callback(ECHO_MONITOR_HANDLE)
ECHO_MONITOR_HANDLE=unreal.register_slate_post_tick_callback(echo_monitor)
