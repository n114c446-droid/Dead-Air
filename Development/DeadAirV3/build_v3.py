from pathlib import Path
ROOT=Path(__file__).parent
s=(ROOT/'build_rhythm_v2.py').read_text(encoding='utf-8-sig')
s=s.replace("def snd(name):return AUDIO+name+'.'+name", "def snd(name):return ('/Game/UI/DeadAir/Audio/V3/' if name in NEW_AUDIO else AUDIO)+name+'.'+name\nNEW_AUDIO={'BGM_EndCredits','SFX_UI_Paper_Open','SFX_UI_Paper_Close','SFX_UI_Card_Select','SFX_Accusation_Confirm','SFX_Accusation_Fail','SFX_Accusation_Success','SFX_EchoGlove_Click'}|{'SFX_Footstep_Carpet_0'+str(i) for i in range(1,5)}")
s=s.replace("0 if i==0 else add", "get('LeadInSeconds') if i==0 else add")
s=s.replace("event('ReceiveBeginPlay')", "exec((ROOT/'helpers_v3.py').read_text(encoding='utf-8'),globals())\nevent('ReceiveBeginPlay')",1)
s=s.replace("reset_game()\n\n# Reuse", "reset_game();go_menu()\nprop_set('CurrentMouseCursor','byte:/Script/SlateCore.EMouseCursor','None',get('Controller'),'PlayerController')\n\n# Reuse",1)
s=s.replace('steps=seq(18)','steps=seq(26)')
s=s.replace("cur(yes);reset_game()\n\ncur(steps[3])", "cur(yes);go_menu()\n\ncur(steps[3])")
s=s.replace("wants=either(inv(phase(0)),inv(eq(get('Overlay'),0)))", "wants=either(inv(eq(get('ScreenMode'),1)),either(inv(phase(0)),inv(eq(get('Overlay'),0))))")
s=s.replace("choose(.25,0,both(phase(0),inv(get('Muted'))))", "choose(.375,0,both(either(eq(get('ScreenMode'),0),both(eq(get('ScreenMode'),1),phase(0))),inv(get('Muted'))))")
s=s.replace("choose(.22,0,both(both(inv(phase(0)),inv(locked())),inv(get('Muted'))))", "choose(.33,0,both(both(inv(phase(0)),inv(locked())),inv(get('Muted'))))")
# Navigation source is adapted before execution; V2 remains unchanged on disk.
s=s.replace("navigation=navigation.replace(\"'短音約", "navigation=navigation.replace(\"'短音約")
marker="exec(compile(navigation,'retained_v1_navigation','exec'),globals())"
s=s.replace(marker,"navigation=adapt_navigation(navigation)\n"+marker)
for i in [15,16,17]:
 s=s.replace('cur(steps['+str(i)+']);','cur(steps['+str(i)+']);yes,no=branch(eq(get(\'ScreenMode\'),1));cur(yes);')
s=s.replace("save_graph('rhythm_v2_graph')", "exec((ROOT/'screens_v3.py').read_text(encoding='utf-8'),globals())\nsave_graph('dead_air_v3_graph')")
exec(compile(s,str(ROOT/'build_rhythm_v2.py'),'exec'),globals())


