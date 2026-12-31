import unreal,json,pathlib,traceback
ROOT=pathlib.Path(r'C:\Users\ASUS\Documents\Codex\2026-11-24\new-chat-10\dialogue_scene')
DATA={'samples':[]};LAST=None
def dialogue_monitor(dt):
 global LAST
 try:
  w=unreal.EditorLevelLibrary.get_game_world()
  if not w:return
  pc=unreal.GameplayStatics.get_player_controller(w,0);h=pc.get_hud() if pc else None
  if not h:return
  d={'class':h.get_class().get_name()}
  for n in ['ScreenMode','DialogueActive','DialogueStage','DialogueNode','DialogueChoice','DialoguePlayed','DialogueFull','DialogueZH1','DialogueEN1','DialogueAt','Clock','MovementLocked','Clues','CaseRoute','CaseSerial','Phase','LobbyVolume']:
   d[n]=h.get_editor_property(n)
  voice=h.get_editor_property('DialogueVoice');d['voice_playing']=bool(voice and voice.is_playing());d['voice_asset']=str(voice.get_editor_property('sound')) if voice else None
  d['movement_ignored']=pc.is_move_input_ignored()
  d['player_x']=unreal.GameplayStatics.get_player_pawn(w,0).get_actor_location().x
  sig=tuple(d[n] for n in ['ScreenMode','DialogueStage','DialogueNode','DialogueChoice','DialogueFull','voice_playing','MovementLocked'])
  if sig!=LAST:DATA['samples'].append(d.copy());LAST=sig
  DATA['current']=d
  (ROOT/'live_monitor.json').write_text(json.dumps(DATA,ensure_ascii=False,indent=2),encoding='utf-8')
 except:
  DATA['error']=traceback.format_exc();(ROOT/'live_monitor.json').write_text(json.dumps(DATA),encoding='utf-8');unreal.unregister_slate_post_tick_callback(DIALOGUE_MONITOR_HANDLE)
DIALOGUE_MONITOR_HANDLE=unreal.register_slate_post_tick_callback(dialogue_monitor)
