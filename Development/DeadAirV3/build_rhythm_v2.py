"""Create editable UE5 Blueprint clipboard text. Does not modify the project."""
import json,math
from pathlib import Path
ROOT=Path(__file__).parent
source=(ROOT/'v1_reference.py').read_text(encoding='utf-8-sig')
# Reuse the verified drawing, camera and navigation helpers from V1.
prefix=source[:source.index('initvars()\n# Initialization')]
exec(compile(prefix,'v1_helpers','exec'),globals())
BASE='/Game/UI/DeadAir/Textures/'
AUDIO='/Game/UI/DeadAir/Audio/V2/'
def snd(name):return AUDIO+name+'.'+name
def clamp(value,a=0,b=1):return call('KismetMathLibrary','FClamp',{'Value':('real',value),'Min':('real',a),'Max':('real',b)},'real')
def absval(v):return op('Abs',v)
def minimum(a,b):return op('FMin',a,b)
def maximum(a,b):return op('FMax',a,b)
def toreal(i):return call('KismetMathLibrary','Conv_IntToDouble',{'InInt':('int',i)},'real')
def floori(v):return call('KismetMathLibrary','FFloor',{'A':('real',v)},'int')
def locked():return either(either(phase(2),phase(3)),either(phase(7),phase(8)))
def play(name,volume=.25):
    call('GameplayStatics','PlaySound2D',{'Sound':('object:/Script/Engine.SoundBase',snd(name)),'VolumeMultiplier':('float',choose(0,volume,get('Muted'))),'PitchMultiplier':('float',1)},pure=False)
def intro_message():return 'A / D 移動；靠近機台 E，按 F 開始'
def reset_game():
    for n,v in [('Lives',3),('Clues',0),('Phase',0),('Zoomed',0),('Overlay',0),('TargetBits',-1),('InputIndex',0),('ToneDown',False),('Entered',''),('Status',intro_message()),('ShowResults',False),('ClueCuePending',False),('ScoreTarget',0),('ScoreShown',0)]:setv(n,v)
    call('Actor','K2_SetActorLocation',{'NewLocation':(VEC,'(X=-40,Y=0,Z=30.2)'),'bSweep':('bool',False),'bTeleport':('bool',True)},pure=False,selfpin=get('Player'))
    pc_call('ResetIgnoreMoveInput',pure=False);setv('MovementLocked',False)
def start_round():
    setv('PreviousBits',get('TargetBits'))
    setv('TargetBits',call('KismetMathLibrary','RandomIntegerInRange',{'Min':('int',0),'Max':('int',31)},'int'))
    setv('TargetBits',choose(imod(iadd(get('TargetBits'),1),32),get('TargetBits'),eq(get('TargetBits'),get('PreviousBits')),'int'))
    for n,v in [('Phase',2),('DemoIndex',0),('InputIndex',0),('Entered',''),('Overlay',0),('ShowResults',False),('ScoreTarget',0),('ScoreShown',0),('ClueCuePending',False),('LastCount',-1),('Status','示範中：淺色節奏跟著聲音出現')]:setv(n,v)
    for i in range(5):
        setv('ExpD'+str(i),duration(i))
        setv('ExpS'+str(i),0 if i==0 else add(add(get('ExpS'+str(i-1)),get('ExpD'+str(i-1))),get('GapSeconds')))
        for n,v in [('ActS'+str(i),0),('ActD'+str(i),0),('ActV'+str(i),False)]:setv(n,v)
    setv('RoundLength',add(get('ExpS4'),get('ExpD4')))
    setv('DemoAt',add(get('Clock'),.15));setv('ToneDown',False)
def record_press():
    setv('MeasuredHold',maximum(0,sub(get('Clock'),get('PressAt'))))
    setv('LastSymbol',choose(1,0,ge(get('MeasuredHold'),get('LongThreshold')),'int'))
    setv('Entered',concat(get('Entered'),choose('-','.',eq(get('LastSymbol'),1),'string')))
    outputs=seq(6)
    for i in range(5):
        cur(outputs[i]);yes,no=branch(eq(get('InputIndex'),i));cur(yes)
        setv('ActS'+str(i),maximum(0,sub(get('PressAt'),get('InputAt'))))
        setv('ActD'+str(i),get('MeasuredHold'));setv('ActV'+str(i),True)
    cur(outputs[5]);setv('InputIndex',iadd(get('InputIndex'),1));setv('ToneDown',False)
def finish_input():
    outputs=seq(2)
    cur(outputs[0]);yes,no=branch(get('ToneDown'));cur(yes);record_press()
    cur(outputs[1])
    for n in ['SymbolPoints','DurationPoints','TimingPoints']:setv(n,0)
    for i in range(5):
        valid=get('ActV'+str(i));length=get('ActD'+str(i));expected=get('ExpD'+str(i))
        symbol=choose(1,0,ge(length,get('LongThreshold')),'int')
        sym=choose(1,0,both(valid,eq(symbol,bit(i))))
        dsim=clamp(sub(1,div(maximum(0,sub(absval(sub(length,expected)),get('DurationFree'))),maximum(.1,mul(expected,.6)))))
        tsim=clamp(sub(1,div(maximum(0,sub(absval(sub(get('ActS'+str(i)),get('ExpS'+str(i)))),get('TimingFree'))),get('TimingWindow'))))
        setv('SymbolPoints',add(get('SymbolPoints'),mul(sym,10)))
        setv('DurationPoints',add(get('DurationPoints'),choose(mul(dsim,6),0,valid)))
        setv('TimingPoints',add(get('TimingPoints'),choose(mul(tsim,4),0,valid)))
    penalty=mul(maximum(0,sub(toreal(get('InputIndex')),5)),5)
    setv('ScoreTarget',floori(add(clamp(sub(add(add(get('SymbolPoints'),get('DurationPoints')),get('TimingPoints')),penalty),0,100),.00001)))
    for n,v in [('Phase',8),('ToneDown',False),('ShowResults',True),('ScoreShown',0),('ResultAt',get('Clock')),('ScoreTickAt',get('Clock')),('Status','正在計算正確率，80% 以上破譯成功')]:setv(n,v)
def resolve_score():
    yes,no=branch(op('GreaterEqual_IntInt',get('ScoreTarget'),80,'int','bool'));cur(yes)
    setv('Phase',4);setv('Clues',iadd(get('Clues'),1));play('SFX_Decode_Success',.25)
    setv('ClueCueAt',add(get('Clock'),.35));setv('ClueCuePending',True)
    setv('Status',choose('本機台線索已收集完成，按 E 離開','破譯成功！F 下一輪，E 離開，或關閉結果視窗',eq(get('Clues'),3),'string'))
    cur(no);setv('Phase',5);setv('Lives',op('Subtract_IntInt',get('Lives'),1,'int'))
    play('SFX_Decode_Fail',.25);play('SFX_Heart_Lose',.2)
    setv('Status','未達 80%，扣一顆心。按 F 換新節奏，E 離開')
def command(name):return {'ResetGame':reset_game,'StartRound':start_round}[name]()

initvars()
extra={
 'LobbyMusic':(AUD,None),'DecoderMusic':(AUD,None),'LobbyVolume':('real',0),'DecoderVolume':('real',0),'ToneVolume':('real',0),
 'LastTone':('bool',False),'KeyVisualAt':('real',-10),'ShowResults':('bool',False),'ClueCuePending':('bool',False),
 'DemoAt':('real',0),'CountdownAt':('real',0),'InputAt':('real',0),'RoundLength':('real',0),'ResultAt':('real',0),'ClueCueAt':('real',0),
 'LastCount':('int',-1),'ScoreTarget':('int',0),'ScoreShown':('int',0),'ScoreTickAt':('real',0),'OldScoreShown':('int',0),
 'SymbolPoints':('real',0),'DurationPoints':('real',0),'TimingPoints':('real',0),
 'DurationFree':('real',.04),'TimingFree':('real',.08),'TimingWindow':('real',.25),'InputGrace':('real',.65),'CountdownBeat':('real',.6),
}
for i in range(5):
    for k,t,v in [('ExpS','real',0),('ExpD','real',0),('ActS','real',0),('ActD','real',0),('ActV','bool',False)]:extra[k+str(i)]=(t,v)
for n,(t,v) in extra.items():g.variables[n]={'type':t,'default':v}
for n,v in [('DotSeconds',.2),('DashSeconds',.6),('GapSeconds',.2),('LongThreshold',.4)]:g.variables[n]['default']=v

event('ReceiveBeginPlay')
setv('Controller',call('GameplayStatics','GetPlayerController',{'PlayerIndex':('int',0)},PC))
setv('Player',call('GameplayStatics','GetPlayerPawn',{'PlayerIndex':('int',0)},'object:/Script/Engine.Pawn'))
for n,cls in [('Machine','BP_MorseMachine'),('Card','BP_InfoCard3D'),('TopCapture','BP_ExplorationCapture')]:
    setv(n,call('GameplayStatics','GetActorOfClass',{'ActorClass':('class:/Script/Engine.Actor','/Game/Blueprints/UI/'+cls+'.'+cls+'_C')},ACT,False))
setv('TopCaptureComponent',call('Actor','GetComponentByClass',{'ComponentClass':('class:/Script/Engine.ActorComponent','/Script/Engine.SceneCaptureComponent2D')},CAP,selfpin=get('TopCapture')))
prop_set('bShowMouseCursor','bool',True,get('Controller'),'PlayerController')
for n,sound in [('ToneAudio','SFX_Morse_Tone_Loop'),('LobbyMusic','BGM_Lobby_Loop'),('DecoderMusic','BGM_Decoder_Loop')]:
    setv(n,call('GameplayStatics','SpawnSound2D',{'Sound':('object:/Script/Engine.SoundBase',snd(sound)),'VolumeMultiplier':('float',0),'PitchMultiplier':('float',1),'bAutoDestroy':('bool',False)},AUD,False))
reset_game()

# Reuse the verified viewport/mouse/player-location setup before the execution sequence.
setup=source[source.index("e=event('ReceiveDrawHUD'"):source.index('steps=seq(15)')]
exec(compile(setup,'v1_viewport_setup','exec'),globals())
steps=seq(18)

cur(steps[0]);yes,no=branch(both(pressed('E'),both(inv(locked()),both(inv(phase(6)),eq(get('Overlay'),0)))));cur(yes)
enter,leave=branch(phase(0));cur(enter);yes,no=branch(get('NearMachine'));cur(yes)
setv('Phase',1);setv('Status','已連接，按 F 示範；示範完倒數後跟按')
cur(leave);yes,no=branch(op('Greater_IntInt',get('Lives'),0,'int','bool'));cur(yes)
setv('Phase',0);setv('ShowResults',False);setv('Status',intro_message())

cur(steps[1]);yes,no=branch(both(pressed('F'),both(either(phase(1),either(phase(4),phase(5))),both(op('Less_IntInt',get('Clues'),3,'int','bool'),op('Greater_IntInt',get('Lives'),0,'int','bool')))));cur(yes);start_round()
cur(steps[2]);yes,no=branch(both(pressed('R'),phase(6)));cur(yes);reset_game()

cur(steps[3]);a=seq(2)
cur(a[0]);yes,no=branch(phase(2));cur(yes)
demo_t=sub(get('Clock'),get('DemoAt'));tone=False
for i in range(5):tone=either(tone,both(ge(demo_t,get('ExpS'+str(i))),lt(demo_t,add(get('ExpS'+str(i)),get('ExpD'+str(i))))))
setv('ToneDown',tone)
yes,no=branch(ge(demo_t,add(get('RoundLength'),.4)));cur(yes)
setv('Phase',7);setv('ToneDown',False);setv('CountdownAt',get('Clock'));setv('LastCount',-1);setv('Status','準備跟按：淺色示範保留，白色是你的輸入')
cur(a[1]);yes,no=branch(phase(7));cur(yes)
count=floori(div(sub(get('Clock'),get('CountdownAt')),get('CountdownBeat')))
changed,notchanged=branch(inv(eq(count,get('LastCount'))));cur(changed)
yes,no=branch(op('Less_IntInt',count,3,'int','bool'));cur(yes);play('SFX_Countdown_Tick',.26);setv('LastCount',count)
cur(no);play('SFX_Countdown_Go',.25);setv('Phase',3);setv('InputAt',get('Clock'));setv('Status','跟著游標：空白鍵短按 . ／按住 -，打完整組才評分')

cur(steps[4]);yes,no=branch(both(phase(3),both(pressed('SpaceBar'),inv(get('ToneDown')))));cur(yes)
setv('PressAt',get('Clock'));setv('ToneDown',True)
cur(steps[5]);yes,no=branch(both(phase(3),both(released('SpaceBar'),get('ToneDown'))));cur(yes);record_press()
cur(steps[6]);yes,no=branch(both(phase(3),ge(sub(get('Clock'),get('InputAt')),add(get('RoundLength'),get('InputGrace')))));cur(yes);finish_input()

# Movement is locked once per transition. Three audio loops fade independently.
cur(steps[7]);a=seq(7)
wants=either(inv(phase(0)),inv(eq(get('Overlay'),0)))
cur(a[0]);yes,no=branch(both(wants,inv(get('MovementLocked'))));cur(yes);pc_call('SetIgnoreMoveInput',{'bNewMoveInput':('bool',True)},pure=False);setv('MovementLocked',True)
cur(a[1]);yes,no=branch(both(inv(wants),get('MovementLocked')));cur(yes);pc_call('ResetIgnoreMoveInput',pure=False);setv('MovementLocked',False)
for out,n,target,speed,component in [
 (a[2],'ToneVolume',choose(.22,0,both(get('ToneDown'),inv(get('Muted')))),100,'ToneAudio'),
 (a[3],'LobbyVolume',choose(.25,0,both(phase(0),inv(get('Muted')))),8,'LobbyMusic'),
 (a[4],'DecoderVolume',choose(.22,0,both(both(inv(phase(0)),inv(locked())),inv(get('Muted')))),8,'DecoderMusic')]:
    cur(out);setv(n,call('KismetMathLibrary','FInterpTo',{'Current':('real',get(n)),'Target':('real',target),'DeltaTime':('real',delta),'InterpSpeed':('real',speed)},'real'))
    call('AudioComponent','SetVolumeMultiplier',{'NewVolumeMultiplier':('float',get(n))},pure=False,selfpin=get(component))
cur(a[5]);different=either(both(get('ToneDown'),inv(get('LastTone'))),both(inv(get('ToneDown')),get('LastTone')))
yes,no=branch(different);cur(yes);setv('KeyVisualAt',get('Clock'))
on,off=branch(get('ToneDown'));cur(on);play('SFX_Key_Down',.18);cur(off);play('SFX_Key_Up',.14)
cur(a[6]);setv('LastTone',get('ToneDown'))

# Reuse the original navigation/camera/layout and base UI. Add a result-modal guard.
navigation=source[source.index('# Mouse navigation'):source.index("save_graph('ui_graph_full')")]
navigation=navigation.replace("both(pressed('LeftMouseButton'),inv(locked()))","both(pressed('LeftMouseButton'),both(inv(locked()),inv(get('ShowResults'))))")
navigation=navigation.replace("cur(steps[12]);panel_texture", "cur(steps[12]);draw_rhythm();panel_texture")
navigation=navigation.replace("'短音約 0.18 秒，長音約 0.54 秒。'","'短音 0.20 秒、長音 0.60 秒；80% 過關。'")

def color(r,gc,b,a=1):return call('KismetMathLibrary','MakeColor',{'R':('float',r),'G':('float',gc),'B':('float',b),'A':('float',a)},COL)
_tex=tex
def tint_tex(texture,x,y,w,h,tint,uv=(0,0,1,1)):
    render_call('DrawTexture',{'Texture':(TEX,texture),'ScreenX':('float',px(x)),'ScreenY':('float',py(y)),'ScreenW':('float',px(w)),'ScreenH':('float',py(h)),'TextureU':('float',uv[0]),'TextureV':('float',uv[1]),'TextureUWidth':('float',uv[2]),'TextureVHeight':('float',uv[3]),'TintColor':(COL,tint),'Scale':('float',1)})
def panel_texture(texture,i):
    x,y,w,h=panel(i)
    if 'Morse_Hand' not in texture:return _tex(texture,x,y,w,h)
    hh=mul(h,.73);fw=minimum(w,mul(hh,1672/941));fh=div(fw,1672/941)
    rect(x,y,w,hh,'(R=0.02,G=0.01,B=0.012,A=1)')
    mid,base=branch(lt(sub(get('Clock'),get('KeyVisualAt')),.065))
    args=(add(x,div(sub(w,fw),2)),add(y,div(sub(hh,fh),2)),fw,fh)
    cur(mid);_tex(BASE+'Morse_Hand_Mid.Morse_Hand_Mid',*args)
    cur(base);_tex(texture,*args)
def draw_rhythm():
    x,y,w,h=panel(2)
    rx=add(x,mul(w,.065));ry=add(y,mul(h,.76));rw=mul(w,.87);rh=mul(h,.145)
    _tex(BASE+'UI_RhythmTrack.UI_RhythmTrack',rx,ry,rw,rh,(.012,.348,.976,.306))
    # A dark display covers the generated pale paper to keep both traces readable.
    bx=add(rx,mul(rw,.045));by=add(ry,mul(rh,.19));bw=mul(rw,.91);bh=mul(rh,.60)
    rect(bx,by,bw,bh,'(R=0.075,G=0.028,B=0.029,A=1)')
    yes,no=branch(ge(toreal(get('TargetBits')),0));cur(yes);draws=seq(13)
    total=add(get('RoundLength'),get('InputGrace'))
    for i in range(5):
        cur(draws[i]);d=get('ExpD'+str(i));s=get('ExpS'+str(i))
        shown=choose(clamp(sub(sub(get('Clock'),get('DemoAt')),s),0,d),d,phase(2))
        rect(add(bx,mul(bw,div(s,total))),add(by,mul(bh,.12)),mul(bw,div(shown,total)),mul(bh,.75),'(R=0.57,G=0.49,B=0.34,A=1)')
        cur(draws[5+i]);yes,no=branch(get('ActV'+str(i)));cur(yes)
        rect(add(bx,mul(bw,div(clamp(get('ActS'+str(i)),0,total),total))),add(by,mul(bh,.31)),mul(bw,div(minimum(get('ActD'+str(i)),sub(total,get('ActS'+str(i)))),total)),mul(bh,.37),'(R=1,G=1,B=1,A=1)')
    cur(draws[10]);yes,no=branch(both(phase(3),get('ToneDown')));cur(yes)
    s=maximum(0,sub(get('PressAt'),get('InputAt')));held=maximum(0,sub(get('Clock'),get('PressAt')))
    rect(add(bx,mul(bw,div(clamp(s,0,total),total))),add(by,mul(bh,.31)),mul(bw,div(minimum(held,maximum(0,sub(total,s))),total)),mul(bh,.37),'(R=1,G=1,B=1,A=1)')
    cur(draws[11]);yes,no=branch(either(phase(2),phase(3)));cur(yes)
    elapsed=choose(sub(get('Clock'),get('DemoAt')),sub(get('Clock'),get('InputAt')),phase(2))
    rect(add(bx,mul(bw,clamp(div(elapsed,total)))),by,2,bh,'(R=1,G=0.76,B=0.26,A=1)')
    cur(draws[12]);yes,no=branch(phase(7));cur(yes)
    count=op('Subtract_IntInt',3,floori(div(sub(get('Clock'),get('CountdownAt')),get('CountdownBeat'))),'int')
    text(istr(count),add(x,mul(w,.47)),add(y,mul(h,.19)),mul(3,div(w,530)))
exec(compile(navigation,'retained_v1_navigation','exec'),globals())

# End-of-round scoring animation and delayed reward / game-over.
cur(steps[15]);a=seq(4)
cur(a[0]);yes,no=branch(phase(8));cur(yes)
setv('OldScoreShown',get('ScoreShown'))
t=clamp(div(sub(get('Clock'),get('ResultAt')),1.15));ease=sub(1,mul(mul(sub(1,t),sub(1,t)),sub(1,t)))
setv('ScoreShown',floori(add(mul(toreal(get('ScoreTarget')),ease),.00001)))
ticks,finish=seq(2)
cur(ticks);yes,no=branch(both(inv(eq(get('OldScoreShown'),get('ScoreShown'))),ge(get('Clock'),get('ScoreTickAt'))));cur(yes);play('SFX_Score_Tick',.12);setv('ScoreTickAt',add(get('Clock'),.065))
cur(finish);yes,no=branch(ge(sub(get('Clock'),get('ResultAt')),1.15));cur(yes);setv('ScoreShown',get('ScoreTarget'));resolve_score()
cur(a[1]);yes,no=branch(both(get('ClueCuePending'),ge(get('Clock'),get('ClueCueAt'))));cur(yes);play('SFX_Clue_Unlock',.36);setv('ClueCuePending',False)
cur(a[2]);yes,no=branch(both(phase(5),both(le(toreal(get('Lives')),0),ge(sub(get('Clock'),get('ResultAt')),3))));cur(yes);setv('Phase',6);setv('ShowResults',False)
cur(a[3]);yes,no=branch(both(inv(locked()),both(pressed('LeftMouseButton'),widget_hit([1000,113,100,48]))));cur(yes);setv('ShowResults',False)

cur(steps[16]);yes,no=branch(both(get('ShowResults'),inv(phase(6))));cur(yes)
rect(158,0,1122,720,'(R=0,G=0,B=0,A=0.82)')
age=sub(get('Clock'),get('ResultAt'));scale=add(.88,mul(.12,clamp(div(age,.23))))
rw=mul(800,scale);rh=mul(534,scale);rx=sub(700,div(rw,2));ry=sub(375,div(rh,2))
_tex(BASE+'UI_ResultPanel.UI_ResultPanel',rx,ry,rw,rh)
text(choose('正在評分',choose('破譯成功','訊號失真',phase(4),'string'),phase(8),'string'),585,181,1.65,'(R=0.21,G=0.07,B=0.035,A=1)')
text('關閉 X',1010,125,.9)
pop=add(1,mul(.06,call('KismetMathLibrary','Sin',{'A':('real',mul(clamp(div(sub(age,1.15),.3)),math.pi))},'real')))
text(concat(istr(get('ScoreShown')),'%'),575,330,mul(4.2,pop),'(R=0.23,G=0.075,B=0.035,A=1)')
text('80% 以上過關',580,422,1.1,'(R=0.23,G=0.075,B=0.035,A=1)')
text(concat('長短音 ',concat(istr(floori(mul(get('SymbolPoints'),2))),'%')),415,500,.95,'(R=0.23,G=0.075,B=0.035,A=1)')
text(concat('長度 ',concat(istr(floori(mul(get('DurationPoints'),100/30))),'%')),615,500,.95,'(R=0.23,G=0.075,B=0.035,A=1)')
text(concat('時機 ',concat(istr(floori(mul(get('TimingPoints'),5))),'%')),805,500,.95,'(R=0.23,G=0.075,B=0.035,A=1)')
text('F 新節奏 / E 離開',565,551,.95,'(R=0.23,G=0.075,B=0.035,A=1)')
yes,no=branch(phase(4));cur(yes)
fxage=clamp(div(sub(age,1.15),1.0));alpha=sub(1,fxage);c=color(1,.85,.43,alpha)
size=add(50,mul(160,fxage))
tint_tex(BASE+'FX_SignalRing.FX_SignalRing',sub(700,div(size,2)),sub(370,div(size,2)),size,size,c,(.145,.146,.711,.706))
for i in range(6):
    theta=i*math.pi/3;dist=add(110,mul(55,fxage));sz=mul(24,sub(1,mul(.65,fxage)))
    tint_tex(BASE+'FX_Sparkle.FX_Sparkle',add(690,mul(dist,math.cos(theta))),add(360,mul(dist,math.sin(theta))),sz,sz,c,(.322,.315,.357,.369))

# Extra clarity when the results modal has been dismissed.
cur(steps[17]);yes,no=branch(either(phase(4),phase(5)));cur(yes)
text(concat('上輪正確率 ',concat(istr(get('ScoreTarget')),'%')),18,485,.78)
save_graph('rhythm_v2_graph')
print(json.dumps({'nodes':len(g.nodes),'variables':len(g.variables),'graph':str(ROOT/'rhythm_v2_graph.txt')},ensure_ascii=True))
