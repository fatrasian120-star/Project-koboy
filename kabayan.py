import bpy, sys, os, math, random, wave
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
pct=int(sys.argv[1]); spp=int(sys.argv[2]); OUT=os.path.abspath(sys.argv[3]); SEL=sys.argv[4]
src=open(os.path.join(HERE,"scene.py")).read()
marks=["# ground with painted","def clump(","# fence","# barn built","# trees","# layered mesas","# salt mountain","def sun("]
P=[src.index(m) for m in marks]
exec(src[:P[0]]); G=compile(src[P[0]:P[1]],"g","exec"); SC=compile(src[P[1]:P[2]],"s","exec"); TREES=compile(src[P[4]:P[5]],"t","exec")
exec(src[P[-1]:].replace("cam.dof.aperture_fstop=2.4","cam.dof.aperture_fstop=2.8"))
import toonparts as TP
for role in ("kabayan","ibu"): TP.parts(role)
CUT=[0,5.1,9.8,13.0,16.3,21.3,26.2,31.1,33.3,36.6,39.2,44.0,49.1,50.6]
LOC=["home","home","road","road","kebun","river","river","river","home","home","home","home","river"]
OX={"home":0,"road":600,"kebun":1200,"river":1800}
def shot(f):
    t=f/24; i=max(k for k in range(13) if t>=CUT[k]); return i,min(1,(t-CUT[i])/(CUT[i+1]-CUT[i])),t-CUT[i]
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
# ---------- sets ----------
def green():
    for m,(a,b) in ((turf,("#2f5a1c","#72a32e")),(gm[0],("#3f6e1e","#76a12c")),(gm[1],("#5c8424","#a2bd45")),(gm[2],("#4a7a22","#8fb23a"))):
        r_=next(n for n in m.node_tree.nodes if n.type=="VALTORGB").color_ramp.elements; r_[0].color=lin(a); r_[-1].color=lin(b)
    for x in dirt.node_tree.nodes:
        if x.type=="VALTORGB" and abs(x.color_ramp.elements[-1].position-.64)<.01: x.color_ramp.elements[0].color=lin("#3b6a20"); x.color_ramp.elements[-1].color=lin("#86ab38")
bamboo=mat("bmb","#c9a352","#9c7a34",14,.5); thatch=mat("thatch","#8a6a32","#c49a4c",11)
leafm=mat("banana","#3f8a2a","#79b63c",3,.55); yellow=mat("ylw","#f2cf3a","#d9a824",5); nk=mat("nangka","#8fa232","#c8b93c",9); white=mat("wht","#ffffff")
def mesh_ball(c,r,m,sq=(1,1,1),parent=None,sub=3):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r); me=bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new("b",me); col.objects.link(o); o.location=c; o.scale=sq; o.parent=parent; return o
def empty(loc):
    o=bpy.data.objects.new("e",None); col.objects.link(o); o.location=loc; return o
def jackfruit(c,s=1.0):
    root=empty(c); mesh_ball((0,0,0),.36*s,nk,(1,.92,1.3),root,4)
    rng=random.Random(5)
    for i in range(260):
        z=1-2*(i+.5)/260; a=i*2.39996; rr=math.sqrt(1-z*z)
        o=mesh_ball((math.cos(a)*rr*.36*s,math.sin(a)*rr*.33*s,z*.468*s),.028*s,nk,parent=root,sub=1)
    box((0,0,.5*s),(.07*s,.07*s,.14*s),wm[1]).parent=root
    return root
def banana(x,y,s=1.0):
    z=height(x,y); limb((x,y,z),(x,y,z+1.7*s),.13*s,.08*s)
    for k in range(8):
        a=k*.8+random.random(); v=[];f=[]
        for i in range(13):
            t=i/12; L=1.5*s*t; w=.3*s*math.sin(math.pi*min(.97,t+.05)); px,py=math.cos(a)*L,math.sin(a)*L; h=1.7*s+1.1*s*t-1.3*s*t*t
            v+=[(x+px-math.sin(a)*w,y+py+math.cos(a)*w,z+h-.06),(x+px,y+py,z+h),(x+px+math.sin(a)*w,y+py-math.cos(a)*w,z+h-.06)]
        for i in range(12):
            q=i*3; f+=[(q,q+1,q+4,q+3),(q+1,q+2,q+5,q+4)]
        obj("bl",v,f,leafm,smooth=True)
def palm(x,y,h=5.0):
    z=height(x,y); limb((x,y,z),(x+.3,y,z+h),.17,.11)
    top=Vector((x+.3,y,z+h))
    for k in range(9):
        a=k*.7; prev=top
        for i in range(1,6):
            t=i/5; p=top+Vector((math.cos(a)*2*t,math.sin(a)*2*t,.9*t-1.6*t*t)); limb(prev,p,.03,.02)
            d=Vector((-math.sin(a),math.cos(a),0))*.45*(1-t*.6); obj("pl",[prev+d,prev,p,p+d-Vector((0,0,.15))],[(0,1,2,3)],leafm); obj("pl",[prev-d,prev,p,p-d-Vector((0,0,.15))],[(0,1,2,3)],leafm); prev=p
def house(cx,cy):
    fz=.7
    for x in (-1.5,0,1.5):
        for y in (0,1.8): box((cx+x,cy+y,fz/2),(.16,.16,fz),wm[2])
    box((cx,cy+.9,fz),(3.6,2.2,.12),wm[1])
    for k in range(-12,13): plank((cx+k*.135,cy+1.6,fz+1.05),(.125,.08,2.0),bamboo if k%2 else wm[1])
    box((cx-.6,cy+1.53,fz+.85),(.75,.06,1.6),mat("door","#2a1a14"))
    box((cx+.9,cy+1.53,fz+1.2),(.7,.06,.6),mat("win","#2a2a34"))
    for dx in (.55,.9,1.25): box((cx+dx,cy+1.48,fz+1.2),(.05,.05,.66),yellow)
    for sg in (-1,1):
        for row in range(9):
            t=(row+.5)/9; x=cx+sg*t*2.3; z=fz+3.35-t*1.25
            for k in range(14):
                o=box((x,cy-.35+k*.17+random.uniform(-.02,.02),z+random.uniform(-.01,.01)),(.34,.165,.06),thatch); o.rotation_euler.y=sg*.5
    obj("gbl",[(cx-1.75,cy+1.62,fz+2.0),(cx+1.75,cy+1.62,fz+2.0),(cx,cy+1.62,fz+3.1)],[(0,1,2)],bamboo)
    for i in range(3): box((cx-.6,cy-.3-i*.22,fz-.18-i*.22),(.8,.24,.07),wm[0])
def bale(cx,cy):
    for x in (-.8,.8):
        for y in (-.3,.3): box((cx+x,cy+y,.22),(.1,.1,.45),wm[2])
    for k in range(9): plank((cx,cy-.34+k*.085,.47),(1.85,.075,.06),bamboo)
    mesh_ball((cx+.68,cy,.57),.14,white,(1,1.5,.7))
CHICK=[]
def chicken(x,y):
    r=empty((x,y,height(x,y))); body=mat("chk","#f4ecd8","#d99a5a",9)
    mesh_ball((0,0,.2),.13,body,(1.3,1,1),r); h=mesh_ball((.17,0,.33),.07,body,parent=r)
    mesh_ball((.25,0,.32),.028,yellow,parent=r); mesh_ball((.17,0,.41),.03,mat("red2","#d8322a"),parent=r)
    for s_ in (-.05,.05): box((0,s_,.04),(.02,.02,.12),yellow).parent=r
    CHICK.append(r)
def nature(ox_name,extra):
    exec(G,globals()); exec(SC,globals()); exec(TREES,globals()); green(); extra()
    for x,y,s in ((-4,7,1.1),(3.8,8,1.0),(-6,12,1.3),(5.5,13,1.2),(-2.5,15,1.1),(2,18,1.3)): banana(x,y,s)
    for x,y,h in ((-7,20,6),(8,23,7),(-11,30,8),(3,34,6)): palm(x,y,h)
def x_home(): house(.9,3.2); bale(-.55,.9); [chicken(x,y) for x,y in ((1.3,-.2),(1.7,.9),(-1.9,2.0))]
def x_road():
    for i in range(-9,10): box((i*.6,3.0,.4),(.07,.07,.85),bamboo)
    for z in (.35,.65): box((0,3.0,z),(11,.05,.06),bamboo)
    house(-4.2,8); chicken(1.6,1.8)
NANG={}
def x_kebun():
    limb((1.0,1.5,0),(1.1,1.6,2.9),.24,.14)
    for k in range(14):
        e=Vector((1.1+random.uniform(-1.2,1.2),1.6+random.uniform(-.6,.8),3.0+random.uniform(-.1,1.0))); limb((1.1,1.6,2.7),e,.07,.02); inst(random.choice(crowns),e,random.uniform(.5,.75))
    jackfruit((.95,1.22,1.55),.6); jackfruit((1.3,1.3,2.1),.5); [banana(x,y,.9) for x,y in ((-2.4,3.5),(2.8,3.0))]
WATER=[]
def x_river():
    wat=mat("riv","#3f93a8",rough=.04)
    nx=120; v=[];f=[]
    for j in range(9):
        for i in range(nx+1): v.append((-14+i*28/nx,1.7+j*.34,.1))
    for j in range(8):
        for i in range(nx):
            a=j*(nx+1)+i; f.append((a,a+1,a+nx+2,a+nx+1))
    WATER.append(obj("river",v,f,wat,smooth=True))
    for i in range(130):
        x=random.uniform(-7,7)
        for y in (1.68,4.45):
            if random.random()<.6: o=inst(random.choice(rocks),(x,y+random.uniform(-.1,.1),.1),random.uniform(.05,.16)); o.scale.z*=.6
    for _ in range(90): inst(random.choice(clumps),(random.uniform(-6,6),random.choice((1.45,4.7))+random.uniform(-.1,.1),.08),random.uniform(1.5,2.4))
for name,extra in (("home",x_home),("road",x_road),("kebun",x_kebun),("river",x_river)):
    old=set(col.objects); nature(name,extra)
    for o in set(col.objects)-old:
        if o.parent is None: o.location.x+=OX[name]
for o in WATER: pass
# clouds + sky
cl=mat("cloud","#fff8ee"); CLOUDS=[]
for name,ox in OX.items():
    for cx,cz in ((-16,30),(10,38),(-2,48),(24,32)):
        r_=empty((ox+cx,100,cz)); CLOUDS.append(r_)
        for k in range(14):
            o=mesh_ball((random.gauss(0,3.5),random.gauss(0,1),random.random()*1.6),random.uniform(1.2,2.6),cl,(1,1,.7),r_,2); o.visible_shadow=False
wd=bpy.data.worlds.new("w"); sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; bg=nt.nodes["Background"]
tc=nt.nodes.new("ShaderNodeTexCoord"); sp_=nt.nodes.new("ShaderNodeSeparateXYZ"); rp=nt.nodes.new("ShaderNodeValToRGB"); e=rp.color_ramp.elements
e[0].color=lin("#e8f0d8"); e[1].position=.55; e[1].color=lin("#2577c8"); x_=e.new(.16); x_.color=lin("#9fd4ee")
nt.links.new(tc.outputs["Generated"],sp_.inputs[0]); nt.links.new(sp_.outputs["Z"],rp.inputs[0]); nt.links.new(rp.outputs[0],bg.inputs["Color"]); bg.inputs["Strength"].default_value=.95
# ---------- props ----------
fruit=jackfruit((0,0,-9),.82)
snail=empty((0,0,-9)); sk=mat("snl","#d9b98a")
mesh_ball((0,0,.05),.07,sk,(2.4,1,.8),snail)
for k,r_ in enumerate((.13,.095,.06,.03)): mesh_ball((-.02,-.01*k,.17),r_,mat("sh%d"%k,("#8a4a24","#c47a34")[k%2]),(1,.55+.12*k,1),snail)
for s_ in (-.03,.03): box((.14,s_,.15),(.012,.012,.14),sk).parent=snail; mesh_ball((.14,s_,.23),.022,mat("blk2","#141010"),parent=snail)
bulb=empty((0,0,-9)); glow=mat("glow","#ffe25a"); b_=glow.node_tree.nodes["Principled BSDF"]; b_.inputs["Emission Color"].default_value=lin("#ffd83a"); b_.inputs["Emission Strength"].default_value=2.5
mesh_ball((0,0,0),.15,glow,parent=bulb); box((0,0,-.18),(.11,.11,.11),mat("met","#8a8f96",rough=.3)).parent=bulb
for k in range(8):
    a=k*math.pi/4; o=box((math.cos(a)*.27,0,math.sin(a)*.27),(.11,.02,.025),glow); o.rotation_euler.y=-a; o.parent=bulb
def text(s,m,size):
    cu=bpy.data.curves.new("t","FONT"); cu.body=s; cu.size=size; cu.align_x="CENTER"; cu.extrude=size*.12; cu.bevel_depth=size*.03; cu.materials.append(m)
    o=bpy.data.objects.new("t",cu); col.objects.link(o); o.rotation_euler=(math.pi/2,0,0); o.location=(0,0,-9); return o
red=mat("red3","#e0332a"); dk=mat("dk3","#1c1830")
zz=[text("Z",white,.22+.07*k) for k in range(3)]; bang=text("!!",red,.55); ask=text("?",yellow,.6); plak=text("PLAK!",red,.45)
splash=[mesh_ball((0,0,-9),.04,white,sub=1) for _ in range(24)]
DUST=[mesh_ball((0,0,-9),.055,mat("dust","#d9b487"),sub=2) for _ in range(14)]
BUTT=[]
for k in range(3):
    r_=empty((0,0,-9)); m_=mat("bt%d"%k,("#f2a93a","#e86aa0","#f4e05a")[k])
    for s_ in (-1,1): mesh_ball((.045*s_,0,0),.05,m_,(1,.15,.75),r_,2)
    BUTT.append(r_)
# ---------- actors ----------
wv=wave.open(os.path.join(HERE,"audio/kabayan.wav")); sr=wv.getframerate(); a_=np.frombuffer(wv.readframes(wv.getnframes()),np.int16).astype(float)
FPS=24; N=int(CUT[-1]*FPS)
rms=np.array([np.sqrt(np.mean(a_[int(i*sr/FPS):int((i+1)*sr/FPS)]**2)+1) if int(i*sr/FPS)<len(a_) else 0 for i in range(N)])
ref=np.percentile(rms,95); op=np.clip((rms-ref*.08)/(ref*.92),0,1)
TALK={"kab":[(19.9,21.0),(26.4,30.7),(40.3,43.9),(48.35,48.9)],"ibu":[(6.9,9.6),(37.8,38.9)]}
#        0 sleep       1 wake          2 walk            3 snail       4 lift         5 idea       6 talk        7 float      8 sleep2     9 ask        10 grumble    11 facepalm    12 end
KAB={0:(-.62,.55),1:(-.62,.55),2:((-1.6,.4),(.2,.4)),3:((-.9,.6),(-.2,.6)),4:(-.05,.62),5:(-.55,.7),6:(-.65,.8),7:(-.75,.7),8:((1.4,.2),(-.62,.55)),9:(-.55,.3),10:(-.55,.3),11:(-.6,.3),12:None}
IBU={1:((1.5,1.6),(.55,1.0)),8:None,9:((1.4,.5),(.55,.3)),10:(.55,.3),11:(.5,.3),12:None}
def place(tab,name):
    def f_(f):
        i,u,sec=shot(f); v=tab.get(i)
        if v is None: return Vector((-300,0,0))
        if isinstance(v[0],tuple):
            (x0,y0),(x1,y1)=v; d={2:1.0,3:1.0,1:.45,8:.55,9:.5}.get(i,1); k=min(1,u/d); x,y=x0+(x1-x0)*k,y0+(y1-y0)*k
        else: x,y=v
        z=0.0
        if name=="kab" and i in (0,8) and not (i==8 and u<.55): z=.1
        if name=="kab" and i==1 and sec>1.8: z=.25*max(0,math.sin((sec-1.8)*5))*(1 if sec<2.45 else 0)
        return Vector((OX[LOC[i]]+x,y,z))
    return f_
groups=[]
def mk(n,role,h,seed,fn):
    old=set(col.objects); t_=TR.Toon(n,role,h,key,co,seed=seed,root=fn); groups.append((t_,list(set(col.objects)-old))); return t_
kroot=place(KAB,"kab"); iroot=place(IBU,"ibu")
kab=mk("kab","kabayan",1.7,3,kroot); ibu=mk("ibu","ibu",1.72,9,iroot)
BASIS={o:o.matrix_basis.copy() for o in groups[0][1]}
def sleeping(f):
    i,u,sec=shot(f); return (i==0) or (i==1 and sec<1.8) or (i==8 and u>=.58)
down=dict(aLx=-1.1,aLy=3.0,aRx=1.3,aRy=3.0)
def K(t,**kw): kab.key(t*FPS,**kw)
def tl(x,pts):
    return float(np.interp(x,[p[0] for p in pts],[p[1] for p in pts]))
def fruit_z(s): return tl(s,[(0,.41),(2.0,.41),(2.35,.48),(2.6,.43),(3.25,.74),(3.45,.69),(3.72,.77),(3.95,.36),(4.1,.49),(4.25,.41)])
def body_drop(s): return tl(s,[(0,0),(.9,0),(1.45,-.85),(2.6,-.95),(3.3,-.15),(3.72,-.05),(4.05,-1.45),(4.2,-1.2),(4.35,-1.35),(5,-1.35)])
def crouch(f):
    i,u,sec=shot(f); return body_drop(sec) if i==4 else 0.0
base=dict(eo=1,mo_smile=.5,mo_open=0,mo_teeth=1,brow_lift=0,brow=0,look=0,tilt=0,lean=0,**down)
def pose(t,**kw):
    d={**base,**kw}; d['brow']=-d['brow']*.28; d['mo_wide']=.55 if d['mo_smile']<0 else .95; d['mo_teeth']=1 if d['mo_smile']>.55 else 0; kab.key(t*FPS,**d)
pose(0,eo=0,mo_smile=.4); pose(6.8,eo=0,mo_smile=.3); pose(6.95,eo=1.3,mo_open=.8,mo_smile=-.4,brow_lift=1,aLy=4.6,aRy=4.6,aLx=-1.6,aRx=1.8); pose(9.6,eo=1,mo_smile=-.3)
pose(9.8,eo=.35,mo_smile=-.5,lean=8,tilt=8); pose(16.2,eo=.35,mo_smile=-.5,lean=8,tilt=8)
grab=dict(fL=1,fR=1,aLx=-1.65,aRx=1.65)
def P4(s,**kw): pose(16.3+s,**{**dict(fL=0,fR=0),**kw})
P4(0,eo=1.3,brow_lift=1,mo_smile=-.3,mo_open=.45)
P4(.9,eo=1,mo_smile=.7,aRx=1.8,aRy=3.6,aLx=-1.8,aLy=3.6)
P4(1.45,**grab,aLy=2.0,aRy=2.0,eo=.8,brow=.5,mo_smile=-.5,lean=4)
P4(2.0,**grab,aLy=1.9,aRy=1.9,eo=0,brow=1,mo_smile=-.9,sweat=1,lean=-4)
P4(2.6,**grab,aLy=2.0,aRy=2.0,eo=0,brow=1,mo_smile=-.9,sweat=1,lean=5)
P4(3.3,**grab,aLy=2.8,aRy=2.8,eo=0,brow=1,mo_smile=-.9,sweat=1,lean=-9,tilt=-7)
P4(3.72,**grab,aLy=3.0,aRy=3.0,eo=1.3,mo_open=.8,mo_smile=-.7,brow_lift=1,sweat=1,lean=9,tilt=9)
P4(4.05,aLx=-2.1,aRx=2.1,aLy=4.6,aRy=4.6,eo=1.3,mo_open=.8,mo_smile=-.7,brow_lift=1,sweat=1,lean=-10,tilt=-10)
P4(4.6,aLx=-1.5,aRx=1.5,aLy=1.6,aRy=1.6,eo=.3,mo_smile=-.6,sweat=1,tilt=8)
P4(4.95,aLx=-1.5,aRx=1.5,aLy=1.6,aRy=1.6,eo=.3,mo_smile=-.6,sweat=1,tilt=8)
for t_ in (26.2,33.3,36.6,39.2): kab.key(t_*FPS,fL=0,fR=0,sweat=0)
pose(21.3,eo=.4,look=.7); pose(23.4,eo=.4,look=.7); pose(23.6,eo=1.3,mo_smile=1,mo_open=.5,brow_lift=1,aRx=1.7,aRy=4.8)
pose(26.2,eo=1,aRx=1.9,aRy=3.6,look=.6,mo_smile=.8); pose(28.6,aRx=1.6,aRy=4.4,look=.6); pose(30.9,aRx=1.9,aRy=3.4,look=.6)
for j in range(9): pose(31.2+j*.25,aRx=1.6+(j%2)*.5,aRy=4.9,mo_smile=1,look=.6)
pose(33.3,eo=.3,mo_smile=.7); pose(35.0,eo=.2,mo_smile=.7); pose(35.2,eo=0,mo_smile=.6)
pose(36.6,eo=.5,mo_smile=.2); pose(39.2,eo=1.3,brow_lift=1,mo_open=.7,mo_smile=-.3,aLy=4.2,aRy=4.2,aLx=-1.7,aRx=1.9)
pose(41.5,brow=.9,mo_smile=-.7,aRx=2.2,aRy=3.9,aLy=3.0); pose(43.5,brow=.9,mo_smile=-.6,aRx=2.3,aRy=3.6); pose(44.2,mo_smile=.6,eo=1); pose(48.9,mo_smile=.9)
ib=dict(fR=0,eo=1,mo_smile=.3,mo_open=0,mo_teeth=1,brow=0,brow_lift=0,look=-.6,tilt=0,lean=0,aLx=-1.1,aLy=3.0,aRx=1.2,aRy=3.0)
def I(t,**kw):
    d={**ib,**kw}; d['brow']=-d['brow']*.28; d['mo_wide']=.55 if d['mo_smile']<0 else .95; d['mo_teeth']=1 if d['mo_smile']>.55 else 0; ibu.key(t*FPS,**d)
I(0); I(6.7,mo_smile=-.5,brow=.5); I(7.0,brow=1,mo_smile=-.6,aLx=-2.0,aLy=4.6,lean=-8); I(9.6,brow=1,mo_smile=-.6,aLx=-1.9,aLy=4.4)
I(36.6,aRx=1.2,aRy=2.9); I(37.9,brow=.5,mo_smile=-.3,aLx=.2,aLy=2.9,aRx=.9,aRy=2.9); I(39.3,brow=.9,mo_smile=-.6,aLx=-.3,aLy=2.9)
I(44.0,eo=.5,mo_smile=-.5,aRx=1.3,aRy=3.0); I(46.6,fR=1,eo=0,mo_smile=-.6,aRx=1.4,aRy=3.2,tilt=-5)
I(47.55,fR=1,eo=0,mo_smile=-.7,aRx=2.4,aRy=5.4,tilt=-8); I(47.85,fR=1,eo=0,mo_smile=-.7,aRx=.25,aRy=4.7,tilt=13)
I(49.1,fR=1,eo=0,mo_smile=-.7,aRx=.25,aRy=4.7,tilt=10)
for t_,n_,root in ((kab,"kab",kroot),(ibu,"ibu",iroot)):
    dist=0
    for f in range(N):
        talking=any(a<=f/FPS<=b for a,b in TALK[n_]); o=float(op[f]) if talking else 0
        t_.talk[f]=dict(o=o,w=.5,t=.5 if o>.15 else 0,acc=0)
        d=root(f)-root(max(0,f-1))
        if d.length>.5: d=Vector((0,0,0))
        d.z=0; w_=min(1,d.length*45); dist+=d.length; ph=dist*5.5
        if abs(d.x)>.002: t_.key(f,dir=1 if d.x>0 else -1)
        br=math.sin(f/FPS*2.6+(1 if n_=="ibu" else 0))*.025
        t_.key(f,lLx=-.34+.45*math.sin(ph)*w_,lRx=.34-.45*math.sin(ph)*w_,lLy=max(0,math.cos(ph))*.4*w_,lRy=max(0,-math.cos(ph))*.4*w_,hop=abs(math.cos(ph))*.08*w_+br+(crouch(f) if n_=='kab' else 0))
    t_.solve(list(range(N)))
if SEL.startswith("f:"): todo=[int(x) for x in SEL[2:].split(",")]
else: i_,n_=map(int,SEL.split("/")); todo=list(range(0,N,2))[i_::n_]
F=TR.paint_faces([kab,ibu],todo,python=sys.executable)
def L3(a,b,u): return Vector(a).lerp(Vector(b),ease(u))
CAMS=[((.9,-4.2,1.5),(-.1,-3.5,1.3),(-.45,.6,.85),(-.55,.6,.85)),((0,-5.4,1.7),(.2,-4.8,1.65),(0,.9,1.2),(.1,.9,1.2)),
 ((-1.2,-4.8,1.5),(.6,-4.6,1.5),(-.8,.5,1),(0,.5,1)),((0,-3.6,.9),(.4,-3.3,.8),(-.1,.5,.65),(.15,.5,.6)),((-.5,-4.6,1.45),(.25,-3.9,1.25),(0,.5,.95),(0,.5,.9)),
 ((-.3,-4.6,1.9),(-.3,-3.6,1.75),(-.15,1.2,1.3),(-.35,1.0,1.45)),((.5,-4.4,1.8),(-.1,-3.7,1.6),(0,1.2,1.0),(-.15,1.2,1.0)),((-.4,-4.6,1.9),(.6,-5.4,2.3),(0,1.5,.9),(.7,2.2,.6)),
 ((.4,-5.2,1.6),(-.2,-4.2,1.35),(.1,.9,1.0),(-.4,.6,.9)),((0,-5,1.65),(0,-4.5,1.6),(0,.4,1.15),(0,.4,1.15)),((-.6,-3.8,1.55),(-.4,-3.4,1.5),(-.3,.3,1.25),(-.3,.3,1.25)),
 ((.2,-5,1.6),(.1,-4.4,1.55),(-.05,.3,1.15),(.05,.3,1.25)),((-.6,-5,2.0),(.3,-5.6,2.3),(-.3,2.2,.6),(.6,2.2,.6))]
def hide(o,h):
    o.hide_render=h
    for c in o.children: hide(c,h)
def scene_at(f):
    i,u,sec=shot(f); t=f/FPS; ox=OX[LOC[i]]; O=Vector((ox,0,0))
    c0,c1,a0,a1=CAMS[i]; cam=L3(c0,c1,u); aim=L3(a0,a1,u)
    cam=aim+(cam-aim)*1.08
    shake=.07*math.sin(t*55)*max(0,1-(t-47.85)*3) if i==11 and t>=47.83 else 0
    if i==1 and 1.8<sec<2.2: shake=.035*math.sin(t*60)
    if i==4 and 3.95<sec<4.35: shake=.06*math.sin(t*60)*(4.35-sec)/.4
    cam+=Vector((.012*math.sin(t*1.7)+shake,0,.01*math.sin(t*2.3)))
    co.location=cam+O; co.rotation_euler=(aim-cam).to_track_quat("-Z","Y").to_euler(); cam_.dof.focus_distance=(aim-cam).length
    kp=kroot(f)
    fr=Vector((0,0,-9)); hide_f=True
    if i==4: sx=.6-.65*ease(sec/1.2); jit=.022*math.sin(t*40)*(1.5<sec<3.75); fr=O+Vector((sx+jit,.28,fruit_z(sec))); hide_f=False
    if i==5: fr=O+Vector((.45,.75,.47)); hide_f=False
    if i==6: fr=O+Vector((.45,1.15,.5+.03*math.sin(t*3))); hide_f=False
    if i==7: v=min(1,sec/.7); p=Vector((.45,1.15,.5)).lerp(Vector((.55,2.3,.2)),ease(v)); p.z+=.6*math.sin(math.pi*v); p.x+=max(0,sec-.7)*1.0; p.z+=.05*math.sin(t*5)*(v>=1); fr=O+p; hide_f=False
    if i==12: fr=O+Vector((-1.6+sec*2.6,2.5,.25+.06*math.sin(t*6))); hide_f=False
    q=sec-3.95 if i==4 else -1; sq=.22*max(0,1-q/.3) if q>=0 else 0; fruit.scale=(1+sq,1+sq,1-sq)
    for k_,d_ in enumerate(DUST):
        a=k_*.9; live=0<=q<.75; d_.location=O+Vector((-.05+math.cos(a)*(.3+q*1.1),.2+math.sin(a)*.3,.06+q*(.5+.1*(k_%3)))) if live else Vector((0,0,-9)); g_=max(.05,1-q/.75); d_.scale=(g_,g_,g_); d_.hide_render=not live
    fruit.location=fr; fruit.rotation_euler=(.12*math.sin(t*3),(sec*.8 if i==12 else .06*math.sin(t*4)) if i>=7 else 0,0); hide(fruit,hide_f)
    snail.location=O+Vector((-1.0+sec*.6,-.05,height(0,0)+.02)) if i==3 else Vector((0,0,-9)); snail.rotation_euler.y=.04*math.sin(t*14); hide(snail,i!=3)
    on=i==5 and sec>2.25; bulb.location=O+Vector((kp.x-ox+.05,.6,2.15+.05*math.sin(t*5))); s_=ease((sec-2.25)/.25) if on else 0; bulb.scale=(s_,s_,s_); hide(bulb,not on)
    for k,o in enumerate(zz):
        show=sleeping(f); p=(t*.55+k/3)%1
        o.location=O+Vector((kp.x-ox+.15+.45*p+.06*math.sin(t*3+k),kp.y-.2,1.15+.85*p)); o.scale=(1-p*.3,)*3; o.hide_render=not show
    bang.location=O+Vector((-.62,.4,2.15+.06*math.sin(t*25))); bang.hide_render=not(i==1 and 1.9<sec<3.6)
    ask.location=O+Vector((.55,.2,2.2+.05*math.sin(t*8))); ask.rotation_euler.z=.25*math.sin(t*6); ask.hide_render=not(i==9 and sec>1.3)
    hit=i==11 and t>=47.83; plak.location=O+Vector((.2,-.2,2.2)); k_=1+.5*max(0,1-(t-47.85)*5) if hit else 0; plak.scale=(k_,k_,k_); plak.rotation_euler.y=-.15; plak.hide_render=not hit
    for k,o in enumerate(splash):
        q=sec-.65 if i==7 else -1; a=k*2.4; live=0<q<.8
        o.location=O+Vector((.55+math.cos(a)*q*(.4+k%4*.15),2.3+math.sin(a)*q*.4,.15+q*(1.6+k%3*.5)-3.2*q*q)) if live else Vector((0,0,-9)); o.hide_render=not live
    for k,c in enumerate(CHICK):
        peck=max(0,math.sin(t*3.3+k*2)); c.rotation_euler=(0,.45*peck,math.sin(t*.7+k)*1.4)
    for k,b in enumerate(BUTT):
        b.location=O+Vector((math.sin(t*(.7+k*.2)+k*2)*1.6,1.2+math.cos(t*.5+k),1.3+.4*math.sin(t*1.9+k)+k*.2)); b.rotation_euler.z=t+k
        for s_,w in zip((-1,1),b.children): w.rotation_euler.y=s_*abs(math.sin(t*18+k))
    for k,c in enumerate(CLOUDS): c.location.x=list(OX.values())[k//4]+(-16,10,-2,24)[k%4]+t*.22
    for w in WATER:
        vs=w.data.vertices; co_=np.empty(len(vs)*3); vs.foreach_get("co",co_); xyz=co_.reshape(-1,3)
        xyz[:,2]=.1+.022*np.sin(xyz[:,0]*4-t*4+xyz[:,1]*2)+.012*np.sin(xyz[:,0]*9-t*7); vs.foreach_set("co",xyz.ravel()); w.data.update()
    bpy.context.view_layer.update()
cam_=co.data
def post(f):
    i,u,sec=shot(f)
    if sleeping(f):
        p=kroot(f); fwd=co.matrix_world.to_quaternion()@Vector((0,0,-1)); piv=p+Vector((0,0,.62))
        M=Matrix.Translation(piv+Vector((.0,0,.12+.012*math.sin(f/FPS*2.4))))@Matrix.Rotation(math.radians(80),4,fwd)@Matrix.Translation(-piv)
        bpy.context.view_layer.update()
        for o in groups[0][1]:
            if o.parent is None: o.matrix_world=M@o.matrix_world
from mathutils import Matrix
sc.render.engine="CYCLES"; c=sc.cycles; c.samples=spp; c.use_denoising=True; c.transparent_max_bounces=32; sc.render.use_persistent_data=True
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=pct; sc.view_settings.view_transform="Standard"
os.makedirs(OUT,exist_ok=True)
for f in todo:
    for o,m in BASIS.items(): o.matrix_basis=m
    scene_at(f); kab.pose(f,F[("kab",f)]); ibu.pose(f,F[("ibu",f)]); post(f)
    sc.render.filepath=os.path.join(OUT,"f%05d.png"%(f//2)); bpy.ops.render.render(write_still=True); print("frame",f,flush=True)
