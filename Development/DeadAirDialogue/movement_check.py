import unreal,pathlib,json,time,traceback
ROOT=pathlib.Path(r'C:\Users\ASUS\Documents\Codex\2026-11-24\new-chat-10\dialogue_scene')
MOVE={'stage':'waiting','started':time.monotonic(),'method':'Synthetic test setup in PIE; original Pawn AddMovementInput, no BP_Player edits.'}
def dialogue_move_check(dt):
 try:
  w=unreal.EditorLevelLibrary.get_game_world()
  if not w:return
  pc=unreal.GameplayStatics.get_player_controller(w,0);h=pc.get_hud();p=unreal.GameplayStatics.get_player_pawn(w,0)
  now=time.monotonic()
  if MOVE['stage']=='waiting':
   if h.get_editor_property('ScreenMode')!=1 or h.get_editor_property('DialogueActive'):return
   MOVE.update(stage='moving',at=now,start_x=p.get_actor_location().x,ignore_move=pc.is_move_input_ignored())
  if MOVE['stage']=='moving':
   p.add_movement_input(unreal.Vector(1,0,0),1.0,False)
   if now-MOVE['at']>.65:
    MOVE.update(stage='finished',end_x=p.get_actor_location().x)
    MOVE['pass']=abs(MOVE['end_x']-MOVE['start_x'])>5 and not MOVE['ignore_move']
    (ROOT/'movement_result.json').write_text(json.dumps(MOVE,indent=2),encoding='utf-8')
    unreal.unregister_slate_post_tick_callback(DIALOGUE_MOVE_HANDLE)
 except:
  MOVE['error']=traceback.format_exc();(ROOT/'movement_result.json').write_text(json.dumps(MOVE),encoding='utf-8');unreal.unregister_slate_post_tick_callback(DIALOGUE_MOVE_HANDLE)
DIALOGUE_MOVE_HANDLE=unreal.register_slate_post_tick_callback(dialogue_move_check)
