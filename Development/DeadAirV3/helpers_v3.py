import json
V3='/Game/UI/DeadAir/V3/Textures/'
def asset(n):return V3+n+'.'+n
v3vars={
 'ScreenMode':('int',0),'MenuPanel':('int',0),'CaseRoute':('int',-1),'CaseSerial':('int',0),
 'SelectedSuspect':('int',-1),'ConfirmPending':('bool',False),'LeadInSeconds':('real',.6),
 'EndingAt':('real',0),'CreditsAt':('real',0),'CreditsDuration':('real',90),
 'CreditsMusic':(AUD,None),'CreditsVolume':('real',0),'CreditsFinished':('bool',False),
 'FootstepAt':('real',0),'FootstepIndex':('int',0),'LastFootstep':('int',-1),
 'PreviousOverlaySound':('int',0),'PreviousZoomSound':('int',0),
 'CursorHover':('bool',False),'CursorClickAt':('real',-10),'CursorRippleAt':('real',-10),'CursorRippleX':('real',0),'CursorRippleY':('real',0),
 'CreditsText':('string','最後的頻率\nDEAD AIR\n\n製作團隊\n\n企劃與劇本\n待填寫\n\n程式與遊戲設計\n待填寫\n\n角色美術\n待填寫\n\n場景與介面美術\n待填寫\n\n音樂與音效\n待填寫\n\n特別感謝\n每一位聆聽這段頻率的人\n\n\n獻給那些未能說完的話\n\n\n感謝遊玩'),
}
for n,(t,v) in v3vars.items():g.variables[n]={'type':t,'default':v}
# Each route is a complete, internally consistent bundle; no separate random clues.
CASES=[
 {'culprit':'A｜投資人','motive':'獨占授權破局，投資人即將面臨違約追償。',
  'evidence':[
   ['01｜殘缺錄音逐字稿','20:14，休息室內傳出兩聲開蓋聲，接著是錶鏈擦過桌面。','死者：「我不會簽獨占補充條款……先把繩子解開。」','背景有舞台致詞聲，錄音在停電前已中斷。'],
   ['02｜物品與工作人員證詞','椅旁發現獨占合約的複寫紙；A 的袖口沾有同色複寫粉。','A 隨身的雙蓋懷錶會連響兩聲，B 的鑰匙與 C 的盒扣不同。','工作人員確認：20:13，A 帶合約走入休息室走廊。'],
   ['03｜摩斯解鎖：停電紀錄','20:15，維修單被送入排程；20:16 才切斷外部通訊。','單上授權碼屬 A 的投資方訪客證，與 A 所稱未離開接待處矛盾。','20:12–15：B 的台上致詞持續錄音；C 與技師在測試室。']],
  'ending':['A｜投資人','A 以獨占合約逼迫好友，拒絕之後將他殺害。','雙蓋懷錶、複寫粉與授權碼，連起休息室和停電排程。','B 的舞台錄音、C 的技師證詞，排除了另外兩人。','20:14 先發生命案；20:16 的停電，是延遲求援的掩飾。']},
 {'culprit':'B｜女主辦者','motive':'死者發現發表會利用設備運輸掩護非法交易。',
  'evidence':[
   ['01｜殘缺錄音逐字稿','20:14，三長一短的鑰匙碰撞聲後，鐵櫃被拉開。','死者：「那批貨不在展品清單裡，我不會替妳掩蓋。」','錄音末端是貨單撕裂聲，沒有停電時才出現的警鈴。'],
   ['02｜物品與工作人員證詞','休息室椅腳下有半張貨單，編號對上 B 保管的暗帳。','B 的主鑰匙圈是三長一短；櫃鎖邊留下相同鑰匙的磨痕。','工作人員於 20:13 將主鑰匙交給 B，直到停電後才收回。'],
   ['03｜摩斯解鎖：停電紀錄','20:15，以主辦方總控鑰匙送出通訊切斷指令；20:16 執行。','B 宣稱當時在台上，但流程表證實該段播放的是預錄致詞。','20:12–15：A 的長途電話有接線員紀錄；C 在技師陪同下測試。']],
  'ending':['B｜女主辦者','B 為掩蓋非法交易，逼迫好友交出貨單，隨後殺人滅口。','鑰匙節奏、被撕的貨單與總控指令，拆穿了台上致詞的假象。','接線員紀錄與技師證詞，分別證明 A、C 不在現場。','她在命案後安排停電，阻止錄音與求援傳到飯店之外。']},
 {'culprit':'C｜共同研發者','motive':'貢獻與權利爭議升高，C 試圖強迫好友撤回技術聲明。',
  'evidence':[
   ['01｜殘缺錄音逐字稿','20:14，先是盒扣一響，接著是一小段彈簧嗡鳴。','死者：「你的貢獻我會公開，但我不會撤回這份聲明。」','盒子被放上桌後，錄音出現掙扎聲，當時室內仍有電。'],
   ['02｜物品與工作人員證詞','椅旁留有彈簧樣品盒的斷扣，斷面能接回 C 的盒蓋。','只有 C 攜帶這款量產樣品盒；A 的懷錶、B 的鑰匙沒有彈簧尾音。','工作人員確認：C 的測試室在 20:13–15 無人值守，訊號可自動播放。'],
   ['03｜摩斯解鎖：停電紀錄','20:15，測試室本機端口寫入斷電排程；20:16 才執行。','C 說自己一直遠端監測，但紀錄顯示監測訊號其實由緩衝重播。','20:12–15：A 在台上答詢有完整錄影；B 與兩名職員核對運單。']],
  'ending':['C｜共同研發者','C 的研究權利主張原本合理，卻以脅迫與殺害好友回應爭議。','斷扣的接合、彈簧尾音與緩衝紀錄，揭穿了自動測試的不在場證明。','A 的答詢錄影與 B 的運單證人，排除了另外兩人。','C 回到測試室寫入停電排程，企圖讓命案與技術故障混在一起。']}
]
(ROOT/'case_routes.json').write_text(json.dumps(CASES,ensure_ascii=False,indent=2),encoding='utf-8')
def route_text(values):return choose(values[0],choose(values[1],values[2],eq(get('CaseRoute'),1),'string'),eq(get('CaseRoute'),0),'string')
def locked():return either(inv(eq(get('ScreenMode'),1)),either(either(phase(2),phase(3)),either(phase(7),phase(8))))
_reset_v2=reset_game
def reset_game():
 _reset_v2()
 for n,v in [('ScreenMode',1),('SelectedSuspect',-1),('ConfirmPending',False),('MenuPanel',0),('CreditsFinished',False),('PreviousOverlaySound',0),('PreviousZoomSound',0)]:setv(n,v)
 setv('CaseRoute',call('KismetMathLibrary','RandomIntegerInRange',{'Min':('int',0),'Max':('int',2)},'int'))
 setv('CaseSerial',iadd(get('CaseSerial'),1))
def go_menu():
 for n,v in [('ScreenMode',0),('Phase',0),('ToneDown',False),('ShowResults',False),('ClueCuePending',False),('Overlay',0),('Zoomed',0),('MenuPanel',0),('Clues',0),('Lives',3),('InputIndex',0),('Entered',''),('TargetBits',-1),('ConfirmPending',False),('SelectedSuspect',-1),('ScoreShown',0),('ScoreTarget',0)]:setv(n,v)
 outs=seq(2);cur(outs[0]);yes,no=branch(call('KismetSystemLibrary','IsValid',{'Object':('object:/Script/CoreUObject.Object',get('CreditsMusic'))},'bool'));cur(yes)
 call('AudioComponent','FadeOut',{'FadeOutDuration':('float',.4),'FadeVolumeLevel':('float',0)},pure=False,selfpin=get('CreditsMusic'))
 cur(outs[1])
def screen(n):return eq(get('ScreenMode'),n)
def ready():return op('GreaterEqual_IntInt',get('Clues'),3,'int','bool')
def button(label,bounds,enabled=True):
 x,y,w,h=bounds
 rect(x,y,w,h,'(R=0.22,G=0.09,B=0.08,A=1)')
 hit=both(widget_hit(bounds),enabled)
 yes,no=branch(hit);cur(yes);rect(x,y,w,2,'(R=0.86,G=0.64,B=0.3,A=1)')
 # Use sequence to rejoin before text, regardless of hover.
 return None
def draw_button(label,bounds,enabled=True):
 a=seq(2);cur(a[0]);button(label,bounds,enabled)
 cur(a[1]);x,y,w,h=bounds;text(label,add(x,18),add(y,14),1.1)
def start_credits():
 setv('ScreenMode',4);setv('CreditsAt',get('Clock'));setv('CreditsFinished',False)
 setv('CreditsMusic',call('GameplayStatics','SpawnSound2D',{'Sound':('object:/Script/Engine.SoundBase',snd('BGM_EndCredits')),'VolumeMultiplier':('float',choose(0,.4,get('Muted'))),'bAutoDestroy':('bool',False)},AUD,False))
def accuse():
 yes,no=branch(eq(get('SelectedSuspect'),get('CaseRoute')));cur(yes)
 setv('ScreenMode',3);setv('EndingAt',get('Clock'));play('SFX_Accusation_Success',.45)
 cur(no);setv('ScreenMode',2);play('SFX_Accusation_Fail',.42)
def open_accusation():
 setv('Overlay',4);setv('SelectedSuspect',-1);setv('ConfirmPending',False);setv('ShowResults',False)
def dark_panel():
 rect(158,0,1122,720,'(R=0.005,G=0.005,B=0.01,A=0.88)')
 rect(210,85,1025,555,'(R=0.075,G=0.025,B=0.035,A=1)')
 rect(210,85,1025,3,'(R=0.8,G=0.58,B=0.26,A=1)')
def draw_dossier():
 yes,no=branch(both(gt(get('OverlayBlend'),.02),op('Less_IntInt',get('Overlay'),4,'int','bool')));cur(yes)
 # Horizontal slide with the same open/close interpolation as the paper sound.
 x=sub(210,mul(50,sub(1,get('OverlayBlend'))))
 rect(158,0,1122,720,'(R=0,G=0,B=0,A=0.72)')
 rect(x,85,1025,555,'(R=0.88,G=0.76,B=0.56,A=1)')
 yes,no=branch(gt(get('OverlayBlend'),.90));cur(yes)
 text(choose('設定',choose('已收集線索','偵探紀錄',eq(get('Overlay'),2),'string'),eq(get('Overlay'),3),'string'),260,120,1.7,'(R=0.16,G=0.05,B=0.04,A=1)')
 text('關閉 ×',1120,120,1.05,'(R=0.16,G=0.05,B=0.04,A=1)')
 a=seq(3)
 cur(a[0]);yes,no=branch(eq(get('Overlay'),1));cur(yes)
 lines=['好友在 20:14 遇害，20:16 飯店才停電。','命案現場：舞台後方私人休息室，好友被綁在椅上。','三人都曾與好友爭執；動機不能單獨證明誰是兇手。','A｜投資人：獨占授權。雙蓋懷錶會響兩聲。','B｜女主辦者：設備運輸。主鑰匙圈三長一短。','C｜共同研發者：研究權利。樣品盒有彈簧尾音。','靠近機台 E → F 聽示範 → 倒數後以空白鍵跟按。','節奏前留白 0.6 秒；三份紀錄解鎖後可指認犯人。']
 for i,line in enumerate(lines):text(line,260,190+i*44,1.05,'(R=0.16,G=0.05,B=0.04,A=1)')
 cur(a[1]);yes,no=branch(eq(get('Overlay'),2));cur(yes);a2=seq(4)
 for j in range(3):
  cur(a2[j]);valid,missing=branch(op('Greater_IntInt',get('Clues'),j,'int','bool'));cur(valid)
  for k in range(4):text(route_text([c['evidence'][j][k] for c in CASES]),260,185+j*130+k*27,1.0 if k else 1.2,'(R=0.16,G=0.05,B=0.04,A=1)')
  cur(missing);text('紀錄 0'+str(j+1)+'｜尚未破譯',260,185+j*130,1.15,'(R=0.35,G=0.25,B=0.18,A=1)')
 cur(a2[3]);text('將聲音、物證與時間線交叉核對，再提交指認。',260,600,1.05,'(R=0.16,G=0.05,B=0.04,A=1)')
 cur(a[2]);yes,no=branch(eq(get('Overlay'),3));cur(yes)
 text(choose('聲音：關閉（點此開啟）','聲音：開啟（點此關閉）',get('Muted'),'string'),260,240,1.3,'(R=0.16,G=0.05,B=0.04,A=1)')
 text('返回主選單會結束目前調查。',260,350,1.1,'(R=0.16,G=0.05,B=0.04,A=1)')
 text('返回主選單',280,417,1.2,'(R=0.16,G=0.05,B=0.04,A=1)')
def adapt_navigation(n):
 n=n.replace('nav=seq(3)','nav=seq(4)').replace('actions=seq(6)','actions=seq(7)').replace('range(3):\n    cur(actions[j])','range(4):\n    cur(actions[j])').replace('cur(actions[i+2])','cur(actions[i+3])')
 n=n.replace('150+j*78','150+j*70').replace("['偵探紀錄','已收集線索','設定']","['偵探紀錄','已收集線索','指認犯人','設定']")
 # Existing overlay 3 is settings; new overlay 4 is accusation.
 n=n.replace("setv('Overlay',choose(0,j+1,eq(get('Overlay'),j+1),'int'))", "oid=[1,2,4,3][j]\n    setv('Overlay',choose(0,oid,eq(get('Overlay'),oid),'int'));setv('ConfirmPending',False)")
 n=n.replace('widget_hit([930,275,100,40])','widget_hit([1110,105,115,50])').replace('widget_hit([430,320,440,62])','widget_hit([250,225,540,65])')
 n=n.replace('for j in range(3):\n    n=\'NoteWidth', 'for j in range(4):\n    n=\'NoteWidth')
 if 'NoteWidth3' not in g.variables:g.variables['NoteWidth3']={'type':'real','default':142}
 n=n.replace("cur(nav[2]);yes,no=", "cur(nav[3]);yes,no=branch(both(both(pressed('LeftMouseButton'),eq(get('Overlay'),3)),widget_hit([250,400,330,62])));cur(yes);go_menu()\ncur(nav[2]);yes,no=")
 begin=n.index('cur(tail[2]);');end=n.index('cur(tail[3]);')
 n=n[:begin]+'cur(tail[2]);draw_dossier()\n\n'+n[end:]
 n=n.replace("text('按 R 整場重新開始'", "text('按 R 返回主選單'")
 n=n.replace("'所有線索會清空，血量恢復三顆心。'", "'回主選單後，可重新開始一局新的調查。'")
 n=n.replace("23,428,.9", "23,472,.9").replace("18,465,.77", "18,510,.77").replace("22,523,.74", "22,585,.74")
 # V2's extra status is outside navigation.
 for i in [10,11,12,13,14]:n=n.replace('cur(steps['+str(i)+']);','cur(steps['+str(i)+']);yes,no=branch(screen(1));cur(yes);')
 return n
