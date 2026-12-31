"""Native Blueprint child HUD; inherited V3 remains intact."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE_WORK=ROOT.parent/'dead_air_v3'
sys.path.insert(0,str(BASE_WORK))
source=(BASE_WORK/'v1_reference.py').read_text(encoding='utf-8-sig')
exec(compile(source[:source.index('initvars()\n# Initialization')],'drawing_helpers','exec'),globals())
ROOT=Path(__file__).resolve().parent
g.variables.update(json.loads((BASE_WORK/'ui_variables.json').read_text(encoding='utf-8')))
NEW={
 'DialoguePlayed':('bool',False),'DialogueActive':('bool',False),'DialogueStage':('int',0),
 'DialogueNode':('int',0),'DialogueChoice':('int',-1),'DialogueAt':('real',0),
 'DialogueSceneAt':('real',0),'DialogueFull':('bool',False),'DialogueVoice':(AUD,None),
 'DialogueZH1':('string',''),'DialogueZH2':('string',''),'DialogueEN1':('string',''),'DialogueEN2':('string',''),
 'DialogueSpeakerZH':('string','艾德溫・卡里爾'),'DialogueSpeakerEN':('string','Edwin Carrier'),
 'DialogueDuration':('real',0),'DialogueRevealSeconds':('real',2.2),'DialogueTransitionAt':('real',-10),
 'DialogueFrameNode':('int',0),'DialogueFrameStage':('int',0),
 'DialogueArrivalBeat':('int',0),
}
for k,(t,v) in NEW.items():g.variables[k]={'type':t,'default':v}
TX='/Game/UI/DeadAir/Dialogue/Textures/'
AU='/Game/UI/DeadAir/Dialogue/Audio/'
def asset(n):return TX+n+'.'+n
def sound(n):return AU+n+'.'+n
def stop_voice():
 o=seq(2);cur(o[0]);yes,no=branch(call('KismetSystemLibrary','IsValid',{'Object':('object:/Script/CoreUObject.Object',get('DialogueVoice'))},'bool'));cur(yes)
 call('AudioComponent','Stop',pure=False,selfpin=get('DialogueVoice'))
 cur(o[1])
def play_ui(n,vol=.3):
 p='/Game/UI/DeadAir/Audio/V3/'+n+'.'+n
 call('GameplayStatics','PlaySound2D',{'Sound':('object:/Script/Engine.SoundBase',p),'VolumeMultiplier':('float',choose(0,vol,get('Muted')))},pure=False)
LINES=[
 ['今、今晚來的人還真多。','我以為……只是個小型發表會。','Q-quite a crowd tonight.','I… I thought this was supposed to be a small presentation.','VO_Carrier_Opening'],
 ['你再捏下去，','講稿就要先上台求救了。','Keep squeezing that script,','and it’ll be the first one onstage asking for help.',None],
 ['慢慢說，','我會在台下聽。','Take your time.','I’ll be in the audience, listening.',None],
 ['你到底在擔心什麼？','','What are you really worried about?','',None],
 ['有那麼大聲嗎？……好吧。','我不捏了。','Was it that loud? …All right.','I’ll stop.', 'VO_Carrier_Reply_Joke'],
 ['那你別坐太遠。','至少……讓我知道你在。','Then don’t sit too far away.','At least… let me know you’re there.','VO_Carrier_Reply_Reassure'],
 ['發明出錯，我還知道怎麼修。可是今晚這些人……','我不知道他們想從我這裡拿走什麼。','If the invention breaks, I know how to fix it. But these people tonight…','I don’t know what they want to take from me.','VO_Carrier_Reply_Worry'],
 ['對了，手套還能用吧？','我昨晚又調整了一下。','By the way, the glove still works, right?','I made a few more adjustments last night.','VO_Carrier_GloveBridge'],
]
def line(i):
 stop_voice();setv('DialogueNode',i);setv('DialogueAt',get('Clock'));setv('DialogueTransitionAt',get('Clock'));setv('DialogueFull',False)
 for k,v in zip(['DialogueZH1','DialogueZH2','DialogueEN1','DialogueEN2'],LINES[i][:4]):setv(k,v)
 player=1<=i<=3
 setv('DialogueSpeakerZH','伊萊亞斯・特納' if player else '艾德溫・卡里爾')
 setv('DialogueSpeakerEN','Elias Turner' if player else 'Edwin Carrier')
 if LINES[i][4]:
  snd= sound(LINES[i][4]);setv('DialogueDuration',call('SoundBase','GetDuration',ret='float',selfpin=None) if False else .0)
  # The duration is filled from the imported SoundWave defaults during preparation.
  duration=call('KismetSystemLibrary','GetObjectName',{'Object':('object:/Script/CoreUObject.Object',snd)},'string') if False else None
  meta=json.loads((ROOT/'audio_durations.json').read_text(encoding='utf-8')) if (ROOT/'audio_durations.json').exists() else {}
  setv('DialogueDuration',meta.get(LINES[i][4],12.0))
  setv('DialogueVoice',call('GameplayStatics','SpawnSound2D',{'Sound':('object:/Script/Engine.SoundBase',snd),'VolumeMultiplier':('float',choose(0,1,get('Muted'))),'bAutoDestroy':('bool',False)},AUD,False))
 else:setv('DialogueDuration',0)
 setv('DialogueStage',3)
def centered(s,y,size=1,color='(R=0.96,G=0.89,B=0.74,A=1)'):
 n=call('HUD','GetTextSize',{'Text':('string',s),'Scale':('float',mul(size,get('ScaleY')))})
 width=n.p('OutWidth','float',True)
 render_call('DrawText',{'Text':('string',s),'ScreenX':('float',sub(px(640),div(width,2))),'ScreenY':('float',py(y)),'Scale':('float',mul(size,get('ScaleY'))),'TextColor':(COL,color)})
def reveal(s):
 return call('KismetStringLibrary','Left',{'SourceString':('string',s),'Count':('int',floori(mul(maximum(0,sub(get('Clock'),get('DialogueAt'))),38)))},'string')
def maximum(a,b):return op('FMax',a,b)
def minimum(a,b):return op('FMin',a,b)
def clamp(v,a=0,b=1):return call('KismetMathLibrary','FClamp',{'Value':('real',v),'Min':('real',a),'Max':('real',b)},'real')
def floori(v):return call('KismetMathLibrary','FFloor',{'A':('real',v)},'int')
def shown(k):return choose(get(k),reveal(get(k)),get('DialogueFull'),'string')

e=event('ReceiveDrawHUD','HUD');sx=e.p('SizeX','int',True);sy=e.p('SizeY','int',True)
# Explicit super call runs the unchanged V3 menu, exploration and rhythm first.
n=Node('K2Node_CallParentFunction','FunctionReference=(MemberParent="/Script/Engine.BlueprintGeneratedClass\'/Game/Blueprints/UI/BP_DeadAirHUD_V3.BP_DeadAirHUD_V3_C\'",MemberName="ReceiveDrawHUD")')
link(g.current,n.p('execute'));bind(n.p('SizeX','int'),sx);bind(n.p('SizeY','int'),sy);cur(n.p('then',out=True))
viewport=pc_call('GetViewportSize')
vw=call('KismetMathLibrary','Conv_IntToDouble',{'InInt':('int',viewport.p('SizeX','int',True))},'real')
vh=call('KismetMathLibrary','Conv_IntToDouble',{'InInt':('int',viewport.p('SizeY','int',True))},'real')
setv('MouseX',sub(get('MouseX'),div(div(sub(vw,px(1280)),2),get('ScaleX'))))
setv('MouseY',sub(get('MouseY'),div(div(sub(vh,py(720)),2),get('ScaleY'))))
outs=seq(7)
cur(outs[0]);yes,no=branch(eq(get('ScreenMode'),0));cur(yes);setv('DialoguePlayed',False)
cur(outs[1]);yes,no=branch(both(eq(get('ScreenMode'),1),inv(get('DialoguePlayed'))));cur(yes)
setv('DialoguePlayed',True);setv('DialogueActive',True);setv('ScreenMode',5);setv('DialogueChoice',-1);setv('DialogueSceneAt',get('Clock'));setv('DialogueAt',get('Clock'));setv('DialogueStage',0);setv('DialogueArrivalBeat',0)
pc_call('SetIgnoreMoveInput',{'bNewMoveInput':('bool',True)},pure=False);setv('MovementLocked',True)
cur(outs[2]);yes,no=branch(both(get('DialogueActive'),eq(get('ScreenMode'),5)));cur(yes)
setv('DialogueFrameNode',get('DialogueNode'));setv('DialogueFrameStage',get('DialogueStage'));logic=seq(5)
cur(logic[0]);yes,no=branch(both(eq(get('DialogueStage'),0),ge(sub(get('Clock'),get('DialogueSceneAt')),.85)));cur(yes);line(0)
cur(logic[1]);yes,no=branch(both(eq(get('DialogueStage'),3),ge(sub(get('Clock'),get('DialogueAt')),get('DialogueRevealSeconds'))));cur(yes);setv('DialogueFull',True)
cur(logic[2]);yes,no=branch(both(both(eq(get('DialogueStage'),3),ge(sub(get('Clock'),get('DialogueTransitionAt')),.2)),either(pressed('LeftMouseButton'),either(pressed('SpaceBar'),pressed('Enter')))));cur(yes)
full,partial=branch(get('DialogueFull'));cur(partial);setv('DialogueFull',True)
cur(full);actions=seq(4)
cur(actions[0]);yes,no=branch(eq(get('DialogueFrameNode'),0));cur(yes);stop_voice();setv('DialogueStage',2);setv('DialogueAt',get('Clock'));play_ui('SFX_UI_Paper_Open')
cur(actions[1]);yes,no=branch(either(eq(get('DialogueFrameNode'),1),either(eq(get('DialogueFrameNode'),2),eq(get('DialogueFrameNode'),3))));cur(yes)
r=seq(3)
for i in range(3):
 cur(r[i]);yes,no=branch(eq(get('DialogueChoice'),i));cur(yes);line(i+4)
cur(actions[2]);yes,no=branch(either(eq(get('DialogueFrameNode'),4),either(eq(get('DialogueFrameNode'),5),eq(get('DialogueFrameNode'),6))));cur(yes);line(7)
cur(actions[3]);yes,no=branch(eq(get('DialogueFrameNode'),7));cur(yes);stop_voice();setv('DialogueActive',False);setv('ScreenMode',1);pc_call('ResetIgnoreMoveInput',pure=False);setv('MovementLocked',False);play_ui('SFX_UI_Paper_Close')
cur(logic[3]);yes,no=branch(both(eq(get('DialogueFrameStage'),2),ge(sub(get('Clock'),get('DialogueAt')),.25)));cur(yes);r=seq(3)
for i in range(3):
 cur(r[i]);hit=both(pressed('LeftMouseButton'),widget_hit([180,324+i*63,920,57]));key=pressed(['One','Two','Three'][i]);yes,no=branch(either(hit,key));cur(yes);setv('DialogueChoice',i);line(i+1);play_ui('SFX_UI_Card_Select',.25)
cur(logic[4]);yes,no=branch(eq(get('DialogueFrameStage'),0));cur(yes);arrival=seq(3)
for i,(delay,sfx,vol) in enumerate([(.12,'SFX_Footstep_Carpet_01',.22),(.42,'SFX_Footstep_Carpet_03',.18),(.66,'SFX_UI_Paper_Open',.12)]):
 cur(arrival[i]);yes,no=branch(both(eq(get('DialogueArrivalBeat'),i),ge(sub(get('Clock'),get('DialogueSceneAt')),delay)));cur(yes);play_ui(sfx,vol);setv('DialogueArrivalBeat',i+1)

cur(outs[3]);yes,no=branch(both(get('DialogueActive'),eq(get('ScreenMode'),5)));cur(yes)
# Duck music while spoken dialogue is active; restore through parent's interpolation.
call('AudioComponent','SetVolumeMultiplier',{'NewVolumeMultiplier':('float',choose(0,.10,get('Muted')))},pure=False,selfpin=get('LobbyMusic'))
setv('LobbyVolume',choose(0,.10,get('Muted')))
tex(asset('BG_HotelLobby_Dialogue'),0,0,1280,720)
rect(0,0,1280,720,'(R=0.02,G=0.01,B=0.02,A=0.16)')
relaxed=either(eq(get('DialogueNode'),4),either(eq(get('DialogueNode'),5),eq(get('DialogueNode'),7)))
r=seq(4)
for i,nm in enumerate(['Carrier_Nervous','Carrier_Relieved']):
 cur(r[i]);yes,no=branch(relaxed if i else inv(relaxed));cur(yes)
 tex(asset(nm),440,4,400,600)
cur(r[2]);rect(48,525,1184,171,'(R=0.055,G=0.025,B=0.04,A=0.97)');rect(48,525,1184,3,'(R=0.75,G=0.53,B=0.25,A=1)');rect(48,693,1184,3,'(R=0.55,G=0.36,B=0.18,A=1)')
centered(get('DialogueSpeakerZH'),533,1.4,'(R=0.95,G=0.73,B=0.38,A=1)');centered(get('DialogueSpeakerEN'),556,1.0,'(R=0.75,G=0.64,B=0.51,A=1)')
centered(shown('DialogueZH1'),579,1.5);centered(shown('DialogueZH2'),605,1.5)
centered(shown('DialogueEN1'),636,1.15,'(R=0.82,G=0.81,B=0.78,A=1)');centered(shown('DialogueEN2'),657,1.15,'(R=0.82,G=0.81,B=0.78,A=1)')
cur(r[3]);yes,no=branch(eq(get('DialogueStage'),2));cur(yes)
options=[('你再捏下去，講稿就要先上台求救了。','Keep squeezing that script and it’ll be the first onstage asking for help.'),('慢慢說，我會在台下聽。','Take your time. I’ll be in the audience, listening.'),('你到底在擔心什麼？','What are you really worried about?')]
for i,(zh,en) in enumerate(options):
 y=add(324+i*63,mul(18,sub(1,clamp(div(sub(get('Clock'),get('DialogueAt')),.25)))))
 rect(180,y,920,57,'(R=0.13,G=0.065,B=0.065,A=0.98)');rect(180,y,3,57,'(R=0.8,G=0.59,B=0.30,A=1)')
 centered(str(i+1)+'  '+zh,add(y,6),1.35);centered(en,add(y,32),1.0,'(R=0.8,G=0.73,B=0.62,A=1)')
cur(outs[4]);yes,no=branch(get('DialogueActive'));cur(yes)
centered(choose('選擇回應 / Choose a response','點擊／空白鍵繼續 · Click / Space to continue',eq(get('DialogueStage'),2),'string'),704,.72)
# Cursor is redrawn above the dialogue, retaining the supplied glove poses.
clicking=down('LeftMouseButton')
tex('/Game/UI/DeadAir/V3/Textures/T_EchoGlove_CursorSheet.T_EchoGlove_CursorSheet',sub(get('MouseX'),2),sub(get('MouseY'),2),44,51,(choose(1515/2172,190/2172,clicking),choose(180/724,140/724,clicking),choose(475/2172,440/2172,clicking),choose(465/724,510/724,clicking)))
cur(outs[5]);yes,no=branch(get('DialogueActive'));cur(yes)
rect(24,18,218,42,'(R=0.055,G=0.025,B=0.04,A=0.9)');text('回主選單 / Main Menu',40,30,1.0)
yes,no=branch(either(pressed('Escape'),both(pressed('LeftMouseButton'),widget_hit([24,18,218,42]))));cur(yes);stop_voice();setv('DialogueActive',False);setv('ScreenMode',0);setv('DialoguePlayed',False)
cur(outs[6]);yes,no=branch(get('DialogueActive'));cur(yes)
fade=sub(1,clamp(div(sub(get('Clock'),get('DialogueSceneAt')),.65)))
col=call('KismetMathLibrary','MakeColor',{'R':('float',0),'G':('float',0),'B':('float',0),'A':('float',fade)},COL)
rect(0,0,1280,720,col)
(ROOT/'dialogue_graph.txt').write_text(g.serialize(),encoding='utf-8')
(ROOT/'new_variables.json').write_text(json.dumps({k:g.variables[k] for k in NEW},ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'dialogue_lines.json').write_text(json.dumps(LINES,ensure_ascii=False,indent=2),encoding='utf-8')
print('Dialogue graph:',len(g.nodes),'nodes')
