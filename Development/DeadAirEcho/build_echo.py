from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
v={
 'EchoMID':('object:/Script/Engine.MaterialInstanceDynamic',None),'EchoAt':('real',-1000),'EchoLastAt':('real',-1000),'EchoCooldown':('real',2.0),'EchoRange':('real',250),'EchoExpandSeconds':('real',1.2),
 'EchoP0':('struct:/Script/CoreUObject.LinearColor','(R=0,G=0,B=-1000,A=0)'), 'EchoP1':('struct:/Script/CoreUObject.LinearColor','(R=0,G=0,B=-1000,A=0)'), 'EchoP2':('struct:/Script/CoreUObject.LinearColor','(R=0,G=0,B=-1000,A=0)'),
 'EchoFoundAt':('real',-1000),'EchoFoundPending':('bool',False),'EchoCount':('int',0),'EchoFoundCount':('int',0),
 'EchoBlinkAt':('real',-1000),'EchoNextBlink':('real',2),'EchoFrame':('int',0),'EchoLastSerial':('int',-1),'EchoListenerReady':('bool',False),
 'TypeAt':('real',0),'TypeLastCount':('int',0),'TypeLastNode':('int',-1),'TypeCount':('int',0),
}
for i in range(3):
 v.pop('EchoP'+str(i))
 for field,val in [('X',0),('Z',0),('T',-1000)]:v['Echo'+field+str(i)]=('real',val)
(ROOT/'echo_vars.json').write_text(json.dumps({k:{'type':t,'default':d} for k,(t,d) in v.items()},ensure_ascii=False,indent=2),encoding='utf-8')
s=(ROOT.parent/'dialogue_scene'/'build_scene.py').read_text(encoding='utf-8')
s=s.replace("for k,(t,v) in NEW.items():", "NEW.update({k:(d['type'],d['default']) for k,d in json.loads((ROOT/'echo_vars.json').read_text(encoding='utf-8')).items()})\nfor k,(t,v) in NEW.items():")
s=s.replace('outs=seq(7)','outs=seq(10)')
s=s.replace("setv('DialogueFull',False)","setv('DialogueFull',not (1<=i<=3))")
s=s.replace("(ROOT/'dialogue_graph.txt').write_text", "exec((ROOT/'echo_nodes.py').read_text(encoding='utf-8'),globals())\n(ROOT/'echo_graph.txt').write_text")
exec(compile(s,str(ROOT/'build_echo.py'),'exec'),globals())
