"""Generate ordinary, editable UE5.6 Blueprint nodes (no runtime Python)."""
from pathlib import Path
import uuid,json
ROOT=Path(__file__).parent
nodes=[]; variables={}; current=None; row=0
def q(s): return '"'+str(s).replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"'
def guid(): return uuid.uuid4().hex.upper()
class Pin:
    def __init__(self,node,name,typ='exec',out=False,value=None,obj=None):
        self.node=node; self.name=name; self.typ=typ; self.out=out; self.value=value; self.obj=obj; self.id=guid(); self.links=[]
class Node:
    def __init__(self,kind,props='',label=None):
        self.name='DA_'+str(len(nodes));self.kind=kind;self.props=props;self.pins={};self.guid=guid();self.label=label
        self.x=(len(nodes)%12)*340; self.y=(len(nodes)//12)*480; nodes.append(self)
    def p(self,name,typ='exec',out=False,value=None,obj=None):
        if name not in self.pins:self.pins[name]=Pin(self,name,typ,out,value,obj)
        return self.pins[name]
def link(src,dst):
    src.links.append(dst);dst.links.append(src);return dst
def bind(p,value):
    if isinstance(value,Pin):link(value,p)
    elif p.typ.startswith(('object:','class:')) and isinstance(value,str) and value.startswith('/'):p.obj=value
    else:p.value=value
    return p
def type_text(typ):
    if typ.startswith('byte:'):return 'PinType.PinCategory="byte",PinType.PinSubCategoryObject="/Script/CoreUObject.Enum\''+typ[5:]+'\'",'
    if typ=='real':return 'PinType.PinCategory="real",PinType.PinSubCategory="double",'
    if typ=='float':return 'PinType.PinCategory="real",PinType.PinSubCategory="float",'
    if typ.startswith('object:'):return 'PinType.PinCategory="object",PinType.PinSubCategoryObject="/Script/CoreUObject.Class\''+typ[7:]+'\'",'
    if typ.startswith('class:'):return 'PinType.PinCategory="class",PinType.PinSubCategoryObject="/Script/CoreUObject.Class\''+typ[6:]+'\'",'
    if typ.startswith('struct:'):return 'PinType.PinCategory="struct",PinType.PinSubCategoryObject="/Script/CoreUObject.ScriptStruct\''+typ[7:]+'\'",'
    return 'PinType.PinCategory='+q(typ)+','
def serialize():
    result=[]
    for n in nodes:
        result += ['Begin Object Class=/Script/BlueprintGraph.'+n.kind+' Name='+q(n.name),n.props,'NodePosX='+str(n.x),'NodePosY='+str(n.y),'NodeGuid='+n.guid]
        if n.label:result+=['NodeComment='+q(n.label),'bCommentBubbleVisible=True']
        for p in n.pins.values():
            s='CustomProperties Pin (PinId='+p.id+',PinName='+q(p.name)+','
            if p.out:s+='Direction="EGPD_Output",'
            s+=type_text(p.typ)
            if p.obj is not None:
                obj=p.obj
                if obj.startswith('/Game/'):
                    cls='BlueprintGeneratedClass' if p.typ.startswith('class:') else 'SoundWave' if 'SoundBase' in p.typ else 'TextureRenderTarget2D' if '/RenderTargets/' in obj else 'Texture2D'
                    obj='/Script/Engine.'+cls+"'"+obj+"'"
                s+='DefaultObject='+q(obj)+','
            elif p.value is not None:s+='DefaultValue='+q(str(p.value) if not isinstance(p.value,bool) else str(p.value).lower())+','
            if p.links:s+='LinkedTo=('+''.join(x.node.name+' '+x.id+',' for x in p.links)+'),'
            s+='PersistentGuid=00000000000000000000000000000000,bHidden=False,bNotConnectable=False,bDefaultValueIsReadOnly=False,bDefaultValueIsIgnored=False,bAdvancedView=False,bOrphanedPin=False,)'
            result.append(s)
        result+=['End Object']
    return '\n'.join(result)
def event(name,owner='Actor'):
    global current
    n=Node('K2Node_Event','EventReference=(MemberParent="/Script/CoreUObject.Class\'/Script/Engine.'+owner+'\'",MemberName='+q(name)+')\nbOverrideFunction=True')
    current=n.p('then',out=True);return n
def custom(name):
    global current
    n=Node('K2Node_CustomEvent','CustomFunctionName='+q(name));current=n.p('then',out=True);return n
def call(owner,name,args={},ret=None,pure=True,selfpin=None,label=None):
    global current
    parent='/Script/Engine.'+owner
    ref='(MemberParent="/Script/CoreUObject.Class\''+parent+'\'",MemberName='+q(name)+')' if owner else '(MemberName='+q(name)+',bSelfContext=True)'
    n=Node('K2Node_CallFunction',('bDefaultsToPureFunc=True\n' if pure else '')+'FunctionReference='+ref,label)
    if selfpin is not None:bind(n.p('self','object:'+parent),selfpin)
    elif owner and owner not in ['HUD','Actor','PlayerController','AudioComponent']:
        n.p('self','object:'+parent,obj='/Script/Engine.Default__'+owner)
    elif not owner:n.p('self','object:/Script/Engine.HUD',value='self')
    if not pure:
        inp=n.p('execute'); out=n.p('then',out=True)
        if current:link(current,inp)
        current=out
    for k,(t,v) in args.items():bind(n.p(k,t),v)
    if ret:return n.p('ReturnValue',ret,out=True)
    return n
def var(name,typ='real',default=None):
    if name not in variables:variables[name]={'type':typ,'default':default}
    n=Node('K2Node_VariableGet','VariableReference=(MemberName='+q(name)+',bSelfContext=True)')
    return n.p(name,variables[name]['type'],out=True)
def get(name):return var(name,variables[name]['type'])
def setv(name,value,typ='real',default=None):
    global current
    if name not in variables:variables[name]={'type':typ,'default':default}
    n=Node('K2Node_VariableSet','VariableReference=(MemberName='+q(name)+',bSelfContext=True)')
    if current:link(current,n.p('execute'))
    bind(n.p(name,variables[name]['type']),value);current=n.p('then',out=True)
    return n
def seq(count):
    global current
    n=Node('K2Node_ExecutionSequence');link(current,n.p('execute'))
    return [n.p('then_'+str(i),out=True) for i in range(count)]
def branch(cond):
    global current
    n=Node('K2Node_IfThenElse');link(current,n.p('execute'));bind(n.p('Condition','bool'),cond)
    return n.p('then',out=True),n.p('else',out=True)
def op(name,a,b=None,typ='real',ret=None):
    args={'A':(typ,a)}
    if b is not None:args['B']=(typ,b)
    return call('KismetMathLibrary',name,args,ret or typ)
def add(a,b):return op('Add_DoubleDouble',a,b)
def sub(a,b):return op('Subtract_DoubleDouble',a,b)
def mul(a,b):return op('Multiply_DoubleDouble',a,b)
def div(a,b):return op('Divide_DoubleDouble',a,b)
def eq(a,b,typ='int'):return op('EqualEqual_'+('IntInt' if typ=='int' else 'DoubleDouble'),a,b,typ,'bool')
def gt(a,b):return op('Greater_DoubleDouble',a,b,ret='bool')
def ge(a,b):return op('GreaterEqual_DoubleDouble',a,b,ret='bool')
def lt(a,b):return op('Less_DoubleDouble',a,b,ret='bool')
def le(a,b):return op('LessEqual_DoubleDouble',a,b,ret='bool')
def both(a,b):return op('BooleanAND',a,b,'bool')
def either(a,b):return op('BooleanOR',a,b,'bool')
def inv(a):return op('Not_PreBool',a,typ='bool')
def iadd(a,b):return op('Add_IntInt',a,b,'int')
def imod(a,b):return op('Percent_IntInt',a,b,'int')
def idiv(a,b):return op('Divide_IntInt',a,b,'int')
def choose(a,b,cond,typ='real'):
    name={'real':'SelectFloat','int':'SelectInt','bool':'SelectBool','string':'SelectString'}[typ]
    owner='KismetMathLibrary'
    return call(owner,name,{'A':(typ,a),'B':(typ,b),('bPickA' if typ!='string' else 'bPickA'):('bool',cond)},typ)
def command(name):return call('',name,pure=False)
def save_graph(name):
    (ROOT/(name+'.txt')).write_text(serialize(),encoding='utf-8')
    (ROOT/'ui_variables.json').write_text(json.dumps(variables,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':
    e=event('ReceiveDrawHUD','HUD'); sx=e.p('SizeX','int',True);sy=e.p('SizeY','int',True)
    call('HUD','DrawText',{'Text':('string','DEAD AIR / UI READY'),'ScreenX':('float',30),'ScreenY':('float',30),'Scale':('float',2),'TextColor':('struct:/Script/CoreUObject.LinearColor','(R=1,G=0.8,B=0.4,A=1)')},pure=False)
    save_graph('ui_graph_test')
