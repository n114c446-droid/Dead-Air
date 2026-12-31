float2 world = float2(Camera.r+(UV.x-.5)*Camera.b,Camera.g+(.5-UV.y)*118.518519);
float nearPlayer=1-smoothstep(12,23,length(world-Player.rg));
float visibility=lerp(.002,.11,nearPlayer);
float3 glow=0;
float4 pulses[3]={float4(Pulse0,step(-999,Pulse0.b)),float4(Pulse1,step(-999,Pulse1.b)),float4(Pulse2,step(-999,Pulse2.b))};
for(int i=0;i<3;i++) {
 float4 p=pulses[i];
 float dist=length(world-p.rg);
 float arrival=dist/max(1,Settings.r/Settings.g);
 float age=Now-p.b;
 float since=age-arrival;
 float sameRoom=step(Room.r,world.x)*step(world.x,Room.g)*step(Room.b,world.y)*step(world.y,145);
 float visible=step(0,since)*step(dist,Settings.r)*saturate(1-(since-Settings.b))*p.a*sameRoom;
 // Existing separate radio, table and counter sprites appear as whole objects
 // once the expanding front reaches their centre, then fade together.
 float2 objectCentre=world;
 float objectArea=0;
 if(world.x>59 && world.x<113 && world.y>26 && world.y<67){objectCentre=float2(85,49);objectArea=1;}
 else if(world.x>53 && world.x<118 && world.y>0 && world.y<=26){objectCentre=float2(85,16);objectArea=1;}
 else if(world.x>-56 && world.x<55 && world.y>0 && world.y<59){objectCentre=float2(-2,35);objectArea=1;}
 if(objectArea>0){float os=age-length(objectCentre-p.rg)/(Settings.r/Settings.g);visible=step(0,os)*step(length(objectCentre-p.rg),Settings.r)*saturate(1-(os-Settings.b))*p.a*sameRoom;}
 visibility=max(visibility,visible);
 float radius=age*(Settings.r/Settings.g);
 if(age>0 && age<Settings.g && p.a>.5){
  float2 q=(world-p.rg)/max(1,radius*2)+.5;
  float4 ring=Texture2DSample(Ring,RingSampler,q);
  float inUV=step(0,q.x)*step(q.x,1)*step(0,q.y)*step(q.y,1);
  glow+=ring.rgb*ring.a*inUV*.75;
 }
}
return SceneColor*visibility+glow;
