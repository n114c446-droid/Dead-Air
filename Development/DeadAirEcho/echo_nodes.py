# Native Blueprint logic appended after the existing dialogue implementation.
MAT='object:/Script/Engine.MaterialInstanceDynamic'
MATIF='object:/Script/Engine.MaterialInterface'
def ecolor(r,g_,b,a):return call('KismetMathLibrary','MakeColor',{'R':('float',r),'G':('float',g_),'B':('float',b),'A':('float',a)},COL)
def realint(i):return call('KismetMathLibrary','Conv_IntToDouble',{'InInt':('int',i)},'real')
def eplay(n,vol):call('GameplayStatics','PlaySound2D',{'Sound':('object:/Script/Engine.SoundBase','/Game/UI/DeadAir/Echo/Audio/'+n+'.'+n),'VolumeMultiplier':('float',choose(0,vol,get('Muted')))},pure=False)
def vparam(n,val):call('MaterialInstanceDynamic','SetVectorParameterValue',{'ParameterName':('name',n),'Value':(COL,val)},pure=False,selfpin=get('EchoMID'))
def coord(actor):
 l=call('Actor','K2_GetActorLocation',ret=VEC,selfpin=actor);b=call('KismetMathLibrary','BreakVector',{'InVec':(VEC,l)});return l,b.p('X','real',True),b.p('Z','real',True)
pl,ex,ez=coord(get('Player'));ml,mx,mz=coord(get('Machine'))
explore=both(eq(get('ScreenMode'),1),both(phase(0),eq(get('Overlay'),0)))
cur(outs[7]);s=seq(6)
cur(s[0]);valid=call('KismetSystemLibrary','IsValid',{'Object':('object:/Script/CoreUObject.Object',get('EchoMID'))},'bool');yes,no=branch(inv(valid));cur(yes)
setv('EchoMID',call('KismetMaterialLibrary','CreateDynamicMaterialInstance',{'Parent':(MATIF,'/Game/UI/DeadAir/Echo/M_EchoExploration.M_EchoExploration')},MAT,False))
cur(s[1]);yes,no=branch(inv(eq(get('EchoLastSerial'),get('CaseSerial'))));cur(yes)
for n,val in [('EchoAt',-1000),('EchoLastAt',-1000),('EchoCount',0),('EchoFoundPending',False)]+[('EchoT'+str(i),-1000) for i in range(3)]:setv(n,val)
setv('EchoLastSerial',get('CaseSerial'))
cur(s[2]);yes,no=branch(both(explore,both(pressed('R'),ge(sub(get('Clock'),get('EchoLastAt')),get('EchoCooldown')))));cur(yes)
for i in [2,1]:
 for k in ['X','Z','T']:setv('Echo'+k+str(i),get('Echo'+k+str(i-1)))
setv('EchoX0',ex);setv('EchoZ0',ez);setv('EchoT0',get('Clock'));setv('EchoAt',get('Clock'));setv('EchoLastAt',get('Clock'));setv('EchoCount',iadd(get('EchoCount'),1));eplay('SFX_EchoGlove_Pulse',.55)
distance=call('KismetMathLibrary','Sqrt',{'A':('real',add(mul(sub(mx,ex),sub(mx,ex)),mul(sub(mz,ez),sub(mz,ez))))},'real')
setv('EchoFoundPending',le(distance,get('EchoRange')));setv('EchoFoundAt',add(get('Clock'),div(distance,div(get('EchoRange'),get('EchoExpandSeconds')))))
cur(s[3]);yes,no=branch(both(explore,both(get('EchoFoundPending'),ge(get('Clock'),get('EchoFoundAt')))));cur(yes)
call('GameplayStatics','PlaySoundAtLocation',{'Sound':('object:/Script/Engine.SoundBase','/Game/UI/DeadAir/Echo/Audio/SFX_EchoGlove_Found.SFX_EchoGlove_Found'),'Location':(VEC,ml),'VolumeMultiplier':('float',choose(0,.45,get('Muted'))),'AttenuationSettings':('object:/Script/Engine.SoundAttenuation','/Game/UI/DeadAir/Echo/ATT_EchoFound.ATT_EchoFound')},pure=False)
setv('EchoFoundPending',False);setv('EchoFoundCount',iadd(get('EchoFoundCount'),1))
cur(s[4]);yes,no=branch(inv(get('EchoListenerReady')));cur(yes)
root=call('Actor','K2_GetRootComponent',ret='object:/Script/Engine.SceneComponent',selfpin=get('Player'))
rotation=call('KismetMathLibrary','MakeRotator',{'Roll':('float',0),'Pitch':('float',0),'Yaw':('float',-90)},ROT)
pc_call('SetAudioListenerOverride',{'AttachToComponent':('object:/Script/Engine.SceneComponent',root),'Location':(VEC,'(X=0.0,Y=0.0,Z=0.0)'),'Rotation':(ROT,rotation)},pure=False);setv('EchoListenerReady',True)
cur(s[5]);yes,no=branch(both(eq(get('ScreenMode'),1),both(eq(get('Overlay'),0),inv(get('ShowResults')))));cur(yes)
for i in range(3):vparam('Pulse'+str(i),ecolor(get('EchoX'+str(i)),get('EchoZ'+str(i)),get('EchoT'+str(i)),choose(1,0,gt(get('EchoT'+str(i)),-999))))
vparam('Player',ecolor(ex,ez,0,0));vparam('Settings',ecolor(get('EchoRange'),get('EchoExpandSeconds'),1.5,1))
call('MaterialInstanceDynamic','SetScalarParameterValue',{'ParameterName':('name','Now'),'Value':('float',get('Clock'))},pure=False,selfpin=get('EchoMID'))
x,y,w,h=panel(1)
render_call('DrawMaterial',{'Material':(MATIF,get('EchoMID')),'ScreenX':('float',px(x)),'ScreenY':('float',py(y)),'ScreenW':('float',px(w)),'ScreenH':('float',py(h)),'MaterialU':('float',0),'MaterialV':('float',0),'MaterialUWidth':('float',1),'MaterialVHeight':('float',1)})
tex('/Game/UI/DeadAir/Textures/UI_WindowFrame.UI_WindowFrame',x,y,w,h)

# Type sound only for Turner; advancing/revealing text cancels future ticks.
cur(outs[8]);a=seq(3)
cur(a[0]);yes,no=branch(inv(eq(get('DialogueNode'),get('TypeLastNode'))));cur(yes);setv('TypeLastNode',get('DialogueNode'));setv('TypeLastCount',0);setv('TypeAt',get('Clock'))
cur(a[1]);playerline=either(eq(get('DialogueNode'),1),either(eq(get('DialogueNode'),2),eq(get('DialogueNode'),3)))
cn=concat(get('DialogueZH1'),get('DialogueZH2'));length=call('KismetStringLibrary','Len',{'S':('string',cn)},'int')
count=floori(minimum(realint(length),mul(maximum(0,sub(get('Clock'),get('DialogueAt'))),38)))
ch=call('KismetStringLibrary','Mid',{'SourceString':('string',cn),'Start':('int',op('Subtract_IntInt',count,1,'int')),'Count':('int',1)},'string')
punct=call('KismetStringLibrary','Contains',{'SearchIn':('string',' ，。！？、…,.!?;: '),'Substring':('string',ch),'bUseCase':('bool',False),'bSearchFromEnd':('bool',False)},'bool')
cond=both(get('DialogueActive'),both(playerline,both(eq(get('DialogueStage'),3),both(inv(get('DialogueFull')),both(op('Greater_IntInt',count,get('TypeLastCount'),'int','bool'),both(ge(sub(get('Clock'),get('TypeAt')),.055),inv(punct)))))))
yes,no=branch(cond);cur(yes);eplay('SFX_Dialogue_TypeTick',.23);setv('TypeAt',get('Clock'));setv('TypeCount',iadd(get('TypeCount'),1))
cur(a[2]);setv('TypeLastCount',count)

# Living eye: irregular blink, pulse alert and directional glances.
cur(outs[9]);a=seq(3)
cur(a[0]);yes,no=branch(ge(get('Clock'),get('EchoNextBlink')));cur(yes);setv('EchoBlinkAt',get('Clock'));setv('EchoNextBlink',add(get('Clock'),call('KismetMathLibrary','RandomFloatInRange',{'Min':('float',3),'Max':('float',6)},'float')))
cur(a[1]);age=sub(get('Clock'),get('EchoBlinkAt'))
frame=choose(choose(1,choose(2,1,lt(age,.16),'int'),lt(age,.07),'int'),0,lt(age,.24),'int')
frame=choose(3,frame,lt(sub(get('Clock'),get('EchoAt')),.55),'int')
setv('EchoFrame',frame)
cur(a[2]);yes,no=branch(eq(get('ScreenMode'),1));cur(yes)
rect(12,550,134,125,'(R=0.025,G=0.025,B=0.04,A=0.92)')
tex('/Game/UI/DeadAir/Echo/Textures/T_EchoGlove_EyeSheet.T_EchoGlove_EyeSheet',42,556,72,72,(add(div(realint(get('EchoFrame')),6),.008),.285,.15,.44))
text(choose('R｜回聲準備','回聲恢復中',ge(sub(get('Clock'),get('EchoLastAt')),get('EchoCooldown')),'string'),22,638,.95)
text('回聲探路 · 靠近按 E',20,663,.68)

# Fix asset class qualifiers for new Material/SoundAttenuation defaults.
old=g.serialize
def echo_serialize():
 s=old()
 s=s.replace("/Script/Engine.Texture2D'/Game/UI/DeadAir/Echo/M_EchoExploration", "/Script/Engine.Material'/Game/UI/DeadAir/Echo/M_EchoExploration")
 s=s.replace("/Script/Engine.Texture2D'/Game/UI/DeadAir/Echo/ATT_EchoFound", "/Script/Engine.SoundAttenuation'/Game/UI/DeadAir/Echo/ATT_EchoFound")
 return s
g.serialize=echo_serialize
