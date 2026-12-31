import ui_graph as g
from ui_graph import *
def cur(p):g.current=p
def arg(t,v):return (t,v)
ACT='object:/Script/Engine.Actor';PC='object:/Script/Engine.PlayerController';AUD='object:/Script/Engine.AudioComponent'
CAP='object:/Script/Engine.SceneCaptureComponent2D'
TEX='object:/Script/Engine.Texture';VEC='struct:/Script/CoreUObject.Vector';ROT='struct:/Script/CoreUObject.Rotator';COL='struct:/Script/CoreUObject.LinearColor';KEY='struct:/Script/InputCore.Key'
BASE='/Game/UI/DeadAir/Textures/'
def prop_set(name,typ,value,target,owner):
    n=Node('K2Node_VariableSet','VariableReference=(MemberParent="/Script/CoreUObject.Class\'/Script/Engine.'+owner+'\'",MemberName='+q(name)+')')
    link(g.current,n.p('execute'));bind(n.p('self','object:/Script/Engine.'+owner),target);bind(n.p(name,typ),value);g.current=n.p('then',out=True)
def pc_call(name,args={},ret=None,pure=True):return call('PlayerController',name,args,ret,pure,get('Controller'))
def timeplus(t):return add(get('Clock'),t)
def phase(n):return eq(get('Phase'),n)
def locked():return either(phase(2),phase(3))
def pressed(key):return pc_call('WasInputKeyJustPressed',{'Key':(KEY,key)},'bool')
def released(key):return pc_call('WasInputKeyJustReleased',{'Key':(KEY,key)},'bool')
def down(key):return pc_call('IsInputKeyDown',{'Key':(KEY,key)},'bool')
def concat(a,b):return call('KismetStringLibrary','Concat_StrStr',{'A':('string',a),'B':('string',b)},'string')
def istr(x):return call('KismetStringLibrary','Conv_IntToString',{'InInt':('int',x)},'string')
def bit(index):
    factor=choose(1,choose(2,choose(4,choose(8,16,eq(index,3),'int'),eq(index,2),'int'),eq(index,1),'int'),eq(index,0),'int')
    return imod(idiv(get('TargetBits'),factor),2)
def duration(index):return choose(get('DashSeconds'),get('DotSeconds'),eq(bit(index),1))
def invoke_if(cond,name):
    yes,no=branch(cond);cur(yes);command(name)
def widget_hit(rect):
    x,y,w,h=rect
    return both(both(ge(get('MouseX'),x),le(get('MouseX'),add(x,w))),both(ge(get('MouseY'),y),le(get('MouseY'),add(y,h))))
def render_call(name,args):return call('HUD',name,args,pure=False)
def px(x):return mul(x,get('ScaleX'))
def py(y):return mul(y,get('ScaleY'))
def rect(x,y,w,h,color):render_call('DrawRect',{'RectColor':(COL,color),'ScreenX':('float',px(x)),'ScreenY':('float',py(y)),'ScreenW':('float',px(w)),'ScreenH':('float',py(h))})
def tex(texture,x,y,w,h,uv=(0,0,1,1),blend='BLEND_Translucent'):
    render_call('DrawTexture',{'Texture':(TEX,texture),'ScreenX':('float',px(x)),'ScreenY':('float',py(y)),'ScreenW':('float',px(w)),'ScreenH':('float',py(h)),'TextureU':('float',uv[0]),'TextureV':('float',uv[1]),'TextureUWidth':('float',uv[2]),'TextureVHeight':('float',uv[3]),'BlendMode':('byte:/Script/Engine.EBlendMode',blend),'TintColor':(COL,'(R=1,G=1,B=1,A=1)'),'Scale':('float',1)})
def text(s,x,y,size=1,color='(R=0.93,G=0.81,B=0.61,A=1)'):
    render_call('DrawText',{'Text':('string',s),'ScreenX':('float',px(x)),'ScreenY':('float',py(y)),'Scale':('float',mul(size,get('ScaleY'))),'TextColor':(COL,color)})
def panel(i):return [get('P'+str(i)+k) for k in ['X','Y','W','H']]
def panel_texture(texture,i):
    x,y,w,h=panel(i)
    if 'Morse_Hand' in texture:
        fw=op('FMin',w,mul(h,1672/941));fh=div(fw,1672/941)
        rect(x,y,w,h,'(R=0.02,G=0.01,B=0.012,A=1)')
        tex(texture,add(x,div(sub(w,fw),2)),add(y,div(sub(h,fh),2)),fw,fh)
    else:tex(texture,x,y,w,h)
def shade_panel(i):
    yes,no=branch(both(inv(eq(get('Zoomed'),0)),inv(eq(get('Zoomed'),i))));cur(yes);rect(*panel(i),'(R=0,G=0,B=0,A=0.6)')
def reset_game():
    for n,v in [('Lives',3),('Clues',0),('Phase',0),('Zoomed',0),('Overlay',0),('TargetBits',-1),('InputIndex',0),('ToneDown',False),('Entered',''),('Status','A / D 移動，靠近機台按 E')]:setv(n,v)
    call('Actor','K2_SetActorLocation',{'NewLocation':(VEC,'(X=-40,Y=0,Z=30.2)'),'bSweep':('bool',False),'bTeleport':('bool',True)},pure=False,selfpin=get('Player'))
    pc_call('ResetIgnoreMoveInput',pure=False);setv('MovementLocked',False)
def start_round():
    setv('PreviousBits',get('TargetBits'))
    setv('TargetBits',call('KismetMathLibrary','RandomIntegerInRange',{'Min':('int',0),'Max':('int',31)},'int'))
    setv('TargetBits',choose(imod(iadd(get('TargetBits'),1),32),get('TargetBits'),eq(get('TargetBits'),get('PreviousBits')),'int'))
    for n,v in [('Phase',2),('DemoIndex',0),('InputIndex',0),('ToneDown',True),('Entered',''),('Overlay',0),('Status','示範中：聽一次，再跟著按')]:setv(n,v)
    setv('NextAt',timeplus(duration(get('DemoIndex'))))
def fail_round():
    setv('Lives',op('Subtract_IntInt',get('Lives'),1,'int'));setv('ToneDown',False)
    yes,no=branch(le(call('KismetMathLibrary','Conv_IntToDouble',{'InInt':('int',get('Lives'))},'real'),0));cur(yes)
    setv('Phase',6);setv('Status','三顆心已用完。按 R 整場重來，清空線索。');setv('Overlay',0)
    cur(no);setv('Phase',5);setv('Status','節奏錯誤，扣一顆心。按 F 換一組新節奏。')
def succeed_round():
    setv('ToneDown',False);setv('Phase',4);setv('Clues',iadd(get('Clues'),1))
    setv('Status',choose('此機台的 3 份測試線索已解鎖。按 E 離開。','破譯成功，獲得線索！按 F 繼續，或 E 離開。',eq(get('Clues'),3),'string'))
def command(name):
    {'ResetGame':reset_game,'StartRound':start_round,'FailRound':fail_round,'SucceedRound':succeed_round}[name]()
def initvars():
    defs={
      'Controller':(PC,None),'Player':(ACT,None),'Machine':(ACT,None),'Card':(ACT,None),'ToneAudio':(AUD,None),'TopCapture':(ACT,None),'TopCaptureComponent':(CAP,None),'PreviousZoom':('int',-1),
      'Phase':('int',0),'Lives':('int',3),'Clues':('int',0),'TargetBits':('int',-1),'PreviousBits':('int',-1),
      'DemoIndex':('int',0),'InputIndex':('int',0),'Zoomed':('int',0),'Overlay':('int',0),
      'Clock':('real',0),'NextAt':('real',0),'PressAt':('real',0),'Deadline':('real',0),
      'MeasuredHold':('real',0),'LastSymbol':('int',0),'ExpectedSymbol':('int',0),
      'DotSeconds':('real',.18),'DashSeconds':('real',.54),'GapSeconds':('real',.24),'LongThreshold':('real',.34),'InputTimeout':('real',8),
      'ToneDown':('bool',False),'AudioDown':('bool',False),'MovementLocked':('bool',False),'Muted':('bool',False),
      'ScaleX':('real',1),'ScaleY':('real',1),'MouseX':('real',0),'MouseY':('real',0),'NearMachine':('bool',False),
      'Flip':('real',0),'OverlayBlend':('real',0),'Entered':('string',''),'Status':('string','A / D 移動，靠近機台按 E'),
      'NoteWidth0':('real',142),'NoteWidth1':('real',142),'NoteWidth2':('real',142),
    }
    normal={1:[170,34,1080,320],2:[170,390,530,292],3:[725,390,525,292]}
    for i,r in normal.items():
        for k,v in zip('XYWH',r):defs['P'+str(i)+k]=('real',v)
    for n,(typ,default) in defs.items():g.variables[n]={'type':typ,'default':default}
initvars()
# Initialization: actor references and a single managed looping audio component.
event('ReceiveBeginPlay')
setv('Controller',call('GameplayStatics','GetPlayerController',{'PlayerIndex':('int',0)},PC))
setv('Player',call('GameplayStatics','GetPlayerPawn',{'PlayerIndex':('int',0)},'object:/Script/Engine.Pawn'))
for name,cls in [('Machine','BP_MorseMachine'),('Card','BP_InfoCard3D'),('TopCapture','BP_ExplorationCapture')]:
    v=call('GameplayStatics','GetActorOfClass',{'ActorClass':('class:/Script/Engine.Actor','/Game/Blueprints/UI/'+cls+'.'+cls+'_C')},ACT,False)
    setv(name,v)
setv('TopCaptureComponent',call('Actor','GetComponentByClass',{'ComponentClass':('class:/Script/Engine.ActorComponent','/Script/Engine.SceneCaptureComponent2D')},CAP,selfpin=get('TopCapture')))
prop_set('bShowMouseCursor','bool',True,get('Controller'),'PlayerController')
audio=call('GameplayStatics','SpawnSound2D',{'Sound':('object:/Script/Engine.SoundBase','/Game/UI/DeadAir/Audio/MorseTone.MorseTone'),'VolumeMultiplier':('float',.22),'PitchMultiplier':('float',1),'bAutoDestroy':('bool',False)},AUD,False)
setv('ToneAudio',audio)
call('AudioComponent','SetPaused',{'bPause':('bool',True)},pure=False,selfpin=get('ToneAudio'))
command('ResetGame')

# Draw event drives the prototype HUD and state machine; every transition is native Blueprint.
e=event('ReceiveDrawHUD','HUD');sx=e.p('SizeX','int',True);sy=e.p('SizeY','int',True)
setv('ScaleX',div(call('KismetMathLibrary','Conv_IntToDouble',{'InInt':('int',sx)},'real'),1280))
setv('ScaleY',div(call('KismetMathLibrary','Conv_IntToDouble',{'InInt':('int',sy)},'real'),720))
setv('Clock',call('GameplayStatics','GetTimeSeconds',{},'real'))
mouse=pc_call('GetMousePosition',ret='bool')
mx=mouse.node.p('LocationX','float',True);my=mouse.node.p('LocationY','float',True)
setv('MouseX',div(mx,get('ScaleX')));setv('MouseY',div(my,get('ScaleY')))
loc=call('Actor','K2_GetActorLocation',ret=VEC,selfpin=get('Player'))
breakp=call('KismetMathLibrary','BreakVector',{'InVec':(VEC,loc)})
playerx=breakp.p('X','real',True)
loc=call('Actor','K2_GetActorLocation',ret=VEC,selfpin=get('Machine'))
breakm=call('KismetMathLibrary','BreakVector',{'InVec':(VEC,loc)})
machx=breakm.p('X','real',True)
setv('NearMachine',le(op('Abs',sub(playerx,machx)),48))
delta=call('GameplayStatics','GetWorldDeltaSeconds',{},'real')
steps=seq(15)

# E enters/exits only between rounds; F starts the next new sequence.
cur(steps[0]);yes,no=branch(both(pressed('E'),both(inv(locked()),eq(get('Overlay'),0))));cur(yes)
yes,no=branch(phase(0));cur(yes)
yes2,no2=branch(get('NearMachine'));cur(yes2);setv('Phase',1);setv('Status','已連接機台。按 F 聽示範，空白鍵跟按。')
cur(no);yes,no=branch(inv(phase(6)));cur(yes);setv('Phase',0);setv('Status','A / D 移動，靠近機台按 E')
cur(steps[1]);invoke_if(both(pressed('F'),both(either(phase(1),either(phase(4),phase(5))),op('Less_IntInt',get('Clues'),3,'int','bool'))),'StartRound')
cur(steps[2]);invoke_if(both(pressed('R'),phase(6)),'ResetGame')

# Demonstration timing: alternating tone and silence; one presentation only.
cur(steps[3]);yes,no=branch(both(phase(2),ge(get('Clock'),get('NextAt'))));cur(yes)
on,off=branch(get('ToneDown'));cur(on);setv('ToneDown',False);setv('NextAt',timeplus(get('GapSeconds')))
cur(off);setv('DemoIndex',iadd(get('DemoIndex'),1))
done,more=branch(op('GreaterEqual_IntInt',get('DemoIndex'),5,'int','bool'));cur(done)
setv('Phase',3);setv('Deadline',timeplus(get('InputTimeout')));setv('Status','輪到你：空白鍵短按＝短音，按住＝長音')
cur(more);setv('ToneDown',True);setv('NextAt',timeplus(duration(get('DemoIndex'))))

# Player input measures the actual press duration, and compares each symbol in order.
cur(steps[4]);yes,no=branch(both(phase(3),pressed('SpaceBar')));cur(yes);setv('PressAt',get('Clock'));setv('ToneDown',True)
cur(steps[5]);yes,no=branch(both(phase(3),both(released('SpaceBar'),get('ToneDown'))));cur(yes)
setv('ToneDown',False)
elapsed=sub(get('Clock'),get('PressAt'))
setv('MeasuredHold',elapsed)
setv('LastSymbol',choose(1,0,ge(get('MeasuredHold'),get('LongThreshold')),'int'))
setv('ExpectedSymbol',bit(get('InputIndex')))
setv('Entered',concat(get('Entered'),choose('-','.',eq(get('LastSymbol'),1),'string')))
valid=both(both(ge(get('MeasuredHold'),0),le(get('MeasuredHold'),1.6)),eq(get('LastSymbol'),get('ExpectedSymbol')))
okay,bad=branch(valid);cur(bad);command('FailRound');cur(okay)
setv('InputIndex',iadd(get('InputIndex'),1));setv('Deadline',timeplus(get('InputTimeout')))
invoke_if(op('GreaterEqual_IntInt',get('InputIndex'),5,'int','bool'),'SucceedRound')
cur(steps[6]);invoke_if(both(phase(3),either(ge(get('Clock'),get('Deadline')),both(get('ToneDown'),gt(sub(get('Clock'),get('PressAt')),1.6)))),'FailRound')

# Lock movement once per transition (avoids stacking IgnoreMoveInput every frame).
cur(steps[7]);substeps=seq(3)
wants=either(inv(phase(0)),inv(eq(get('Overlay'),0)))
cur(substeps[0]);yes,no=branch(both(wants,inv(get('MovementLocked'))));cur(yes);pc_call('SetIgnoreMoveInput',{'bNewMoveInput':('bool',True)},pure=False);setv('MovementLocked',True)
cur(substeps[1]);yes,no=branch(both(inv(wants),get('MovementLocked')));cur(yes);pc_call('ResetIgnoreMoveInput',pure=False);setv('MovementLocked',False)
cur(substeps[2]);desired=both(get('ToneDown'),inv(get('Muted')))
changed=either(both(desired,inv(get('AudioDown'))),both(inv(desired),get('AudioDown')))
yes,no=branch(changed);cur(yes);call('AudioComponent','SetPaused',{'bPause':('bool',inv(desired))},pure=False,selfpin=get('ToneAudio'));setv('AudioDown',desired)

# Mouse navigation is locked during demonstration and input, but opens at round end.
cur(steps[8]);nav=seq(3)
cur(nav[0]);yes,no=branch(both(pressed('LeftMouseButton'),inv(locked())));cur(yes)
actions=seq(6)
for j in range(3):
    cur(actions[j]);yes,no=branch(widget_hit([12,150+j*78,get('NoteWidth'+str(j)),58]));cur(yes)
    setv('Overlay',choose(0,j+1,eq(get('Overlay'),j+1),'int'))
for i in range(1,4):
    cur(actions[i+2]);yes,no=branch(both(eq(get('Overlay'),0),widget_hit(panel(i))));cur(yes)
    setv('Zoomed',choose(0,i,eq(get('Zoomed'),i),'int'))
cur(nav[1]);close_click=both(pressed('LeftMouseButton'),both(inv(eq(get('Overlay'),0)),widget_hit([930,275,100,40])))
yes,no=branch(both(either(pressed('Escape'),close_click),inv(locked())));cur(yes);setv('Overlay',0);setv('Zoomed',0)
cur(nav[2]);yes,no=branch(both(both(pressed('LeftMouseButton'),eq(get('Overlay'),3)),widget_hit([430,320,440,62])));cur(yes);setv('Muted',inv(get('Muted')))

# Smooth open/close and the genuine 3D board turn.
cur(steps[9]);motion=seq(3)
cur(motion[0]);yes,no=branch(inv(eq(get('PreviousZoom'),get('Zoomed'))));cur(yes)
call('KismetRenderingLibrary','ResizeRenderTarget2D',{'TextureRenderTarget':('object:/Script/Engine.TextureRenderTarget2D','/Game/UI/DeadAir/RenderTargets/RT_Exploration.RT_Exploration'),'Width':('int',1536),'Height':('int',choose(960,480,eq(get('Zoomed'),1),'int'))},pure=False)
prop_set('OrthoWidth','float',choose(280,400,eq(get('Zoomed'),1)),get('TopCaptureComponent'),'SceneCaptureComponent2D')
setv('PreviousZoom',get('Zoomed'))
cur(motion[2])
location=call('KismetMathLibrary','MakeVector',{'X':('real',choose(call('KismetMathLibrary','FClamp',{'Value':('real',playerx),'Min':('real',-60),'Max':('real',60)},'real'),0,eq(get('Zoomed'),1))),'Y':('real',500),'Z':('real',choose(70,48,eq(get('Zoomed'),1)))},VEC)
call('Actor','K2_SetActorLocation',{'NewLocation':(VEC,location),'bSweep':('bool',False),'bTeleport':('bool',True)},pure=False,selfpin=get('TopCapture'))
cur(motion[1]);target=choose(0,180,phase(0))
setv('Flip',call('KismetMathLibrary','FInterpTo',{'Current':('real',get('Flip')),'Target':('real',target),'DeltaTime':('real',delta),'InterpSpeed':('real',7)},'real'))
rotation=call('KismetMathLibrary','MakeRotator',{'Roll':('float',90),'Pitch':('float',0),'Yaw':('float',get('Flip'))},ROT)
call('Actor','K2_SetActorRotation',{'NewRotation':(ROT,rotation),'bTeleportPhysics':('bool',False)},pure=False,selfpin=get('Card'))
normal={1:[170,34,1080,320],2:[170,390,530,292],3:[725,390,525,292]}
for i in range(1,4):
    thumb=[170,75+(i-1)*145,145,110]
    large=[330,58,910,568]
    for k,a,b,c in zip('XYWH',normal[i],thumb,large):
        v=choose(a,choose(c,b,eq(get('Zoomed'),i)),eq(get('Zoomed'),0))
        n='P'+str(i)+k
        setv(n,call('KismetMathLibrary','FInterpTo',{'Current':('real',get(n)),'Target':('real',v),'DeltaTime':('real',delta),'InterpSpeed':('real',12)},'real'))
for j in range(3):
    n='NoteWidth'+str(j)
    target=choose(168,142,widget_hit([12,150+j*78,168,58]))
    setv(n,call('KismetMathLibrary','FInterpTo',{'Current':('real',get(n)),'Target':('real',target),'DeltaTime':('real',delta),'InterpSpeed':('real',12)},'real'))
setv('OverlayBlend',call('KismetMathLibrary','FInterpTo',{'Current':('real',get('OverlayBlend')),'Target':('real',choose(0,1,eq(get('Overlay'),0))),'DeltaTime':('real',delta),'InterpSpeed':('real',12)},'real'))

# Common background and live exploration view.
cur(steps[10]);rect(0,0,1280,720,'(R=0.027,G=0.016,B=0.019,A=1)')
rect(0,0,158,720,'(R=0.065,G=0.029,B=0.033,A=1)')
text('DEAD AIR',16,40,1.55);text('最後的頻率',16,76,1.05);text('偵探手札',16,116,.82)
panel_texture('/Game/UI/DeadAir/RenderTargets/RT_Exploration.RT_Exploration',1)
panel_texture(BASE+'UI_WindowFrame.UI_WindowFrame',1)
shade_panel(1)

# Hand close-up, with identical positioning for both poses.
cur(steps[11]);tone,silent=branch(get('ToneDown'));cur(tone);panel_texture(BASE+'Morse_Hand_Down.Morse_Hand_Down',2)
cur(silent);panel_texture(BASE+'Morse_Hand_Up.Morse_Hand_Up',2)
cur(steps[12]);panel_texture(BASE+'UI_WindowFrame.UI_WindowFrame',2);shade_panel(2)

# 3D information card. Text and hearts are drawn once it faces the camera.
cur(steps[13]);panes=seq(4)
cur(panes[0]);panel_texture('/Game/UI/DeadAir/RenderTargets/RT_InfoCard.RT_InfoCard',3)
x,y,w,h=panel(3)
cur(panes[1]);yes,no=branch(lt(get('Flip'),4));cur(yes)
for j in range(3):
    filled,empty=branch(op('Greater_IntInt',get('Lives'),j,'int','bool'))
    # Each heart is a separate execution-sequence output, keeping subsequent hearts reachable.
    cur(filled);tex(BASE+'UI_Heart_Full.UI_Heart_Full',add(x,mul(w,.31+j*.14)),add(y,mul(h,.22)),mul(w,.1),mul(h,.17))
    cur(empty);tex(BASE+'UI_Heart_Empty.UI_Heart_Empty',add(x,mul(w,.31+j*.14)),add(y,mul(h,.22)),mul(w,.1),mul(h,.17))
    if j<2:
        # Rejoin by an explicit custom rendering event would be cumbersome; draw all hearts in a sequence below.
        break
cur(panes[2]);yes,no=branch(gt(get('Flip'),176));cur(yes)
tex(BASE+'UI_Decoder.UI_Decoder',add(x,mul(w,.37)),add(y,mul(h,.15)),mul(w,.27),mul(h,.43))
text(get('Entered'),add(x,mul(w,.31)),add(y,mul(h,.66)),mul(.9,div(w,525)))
cur(panes[3]);shade_panel(3)

# Fixed footer/status and sticky-note navigation.
cur(steps[14]);tail=seq(5)
cur(tail[0]);text(get('Status'),178,357,.92)
text('點選區域放大／再點還原　｜　本輪進行時鎖定切換',180,693,.7)
for j,label in enumerate(['偵探紀錄','已收集線索','設定']):
    y=150+j*78; nw=get('NoteWidth'+str(j))
    # Three horizontal slices preserve the spine and paper corner during hover extension.
    tex(BASE+'UI_StickyNote.UI_StickyNote',10,y,27,58,(.055,.165,.15,.66))
    tex(BASE+'UI_StickyNote.UI_StickyNote',37,y,sub(nw,47),58,(.205,.165,.62,.66))
    tex(BASE+'UI_StickyNote.UI_StickyNote',sub(nw,10),y,20,58,(.825,.165,.115,.66))
    text(label,44,y+18,.83,'(R=0.17,G=0.06,B=0.045,A=1)')
text(concat('線索 ',concat(istr(get('Clues')),' / 3')),23,428,.9)
text(concat('剩餘機會 ',concat(istr(get('Lives')),' / 3')),18,465,.77)

cur(tail[1]);yes,no=branch(lt(get('Flip'),4));cur(yes);front=seq(3)
x,y,w,h=panel(3)
for j in [1,2]:
    cur(front[j-1]);filled,empty=branch(op('Greater_IntInt',get('Lives'),j,'int','bool'))
    cur(filled);tex(BASE+'UI_Heart_Full.UI_Heart_Full',add(x,mul(w,.31+j*.14)),add(y,mul(h,.22)),mul(w,.1),mul(h,.17))
    cur(empty);tex(BASE+'UI_Heart_Empty.UI_Heart_Empty',add(x,mul(w,.31+j*.14)),add(y,mul(h,.22)),mul(w,.1),mul(h,.17))
cur(front[2]);text(concat('已收集線索：',concat(istr(get('Clues')),' / 3')),add(x,mul(w,.25)),add(y,mul(h,.46)),mul(.9,div(w,525)),'(R=0.20,G=0.075,B=0.04,A=1)')
text('靠近機台 E　開始破譯 F',add(x,mul(w,.23)),add(y,mul(h,.60)),mul(.78,div(w,525)),'(R=0.20,G=0.075,B=0.04,A=1)')

cur(tail[2]);yes,no=branch(gt(get('OverlayBlend'),.02));cur(yes)
rect(158,0,1122,720,'(R=0,G=0,B=0,A=0.78)')
blend=get('OverlayBlend');ox=sub(704,mul(420,blend));oy=sub(360,mul(260,blend))
tex(BASE+'UI_CardFront_fixed.UI_CardFront_fixed',ox,oy,mul(840,blend),mul(520,blend))
text(choose('設定',choose('已收集線索','偵探紀錄',eq(get('Overlay'),2),'string'),eq(get('Overlay'),3),'string'),584,285,1.4,'(R=0.2,G=0.075,B=0.04,A=1)')
text('關閉 ×',940,285,1,'(R=0.2,G=0.075,B=0.04,A=1)')
branches=seq(3)
cur(branches[0]);yes,no=branch(eq(get('Overlay'),1));cur(yes);text('E 接觸機台 → F 聽一次 → 空白鍵跟按',410,340,1.1,'(R=0.2,G=0.075,B=0.04,A=1)')
text('失敗扣一顆心；三顆心用完，整場重新開始。',410,390,1,'(R=0.2,G=0.075,B=0.04,A=1)')
text('短音約 0.18 秒，長音約 0.54 秒。',410,440,1.05,'(R=0.2,G=0.075,B=0.04,A=1)')
cur(branches[1]);yes,no=branch(eq(get('Overlay'),2));cur(yes)
clues=seq(3)
for j in range(3):
    cur(clues[j]);yes,no=branch(op('Greater_IntInt',get('Clues'),j,'int','bool'));cur(yes)
    text('線索 0'+str(j+1)+'：機台記錄已解鎖（暫用內容）',412,340+j*50,1.05,'(R=0.2,G=0.075,B=0.04,A=1)')
cur(branches[2]);yes,no=branch(eq(get('Overlay'),3));cur(yes)
text(choose('聲音：關閉（點此開啟）','聲音：開啟（點此關閉）',get('Muted'),'string'),430,335,1.2,'(R=0.2,G=0.075,B=0.04,A=1)')

cur(tail[3]);yes,no=branch(phase(6));cur(yes)
rect(158,0,1122,720,'(R=0,G=0,B=0,A=0.88)');text('訊號中斷',515,265,2);text('按 R 整場重新開始',490,340,1.3);text('所有線索會清空，血量恢復三顆心。',425,397,1)
cur(tail[4]);yes,no=branch(locked());cur(yes);text('本輪進行中　視窗切換已鎖定',22,523,.74)
save_graph('ui_graph_full')
print('Generated',len(g.nodes),'nodes and',len(g.variables),'variables')

