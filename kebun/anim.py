import os, sys, math, random, wave
HERE_=os.path.dirname(os.path.abspath(__file__)); ARG=sys.argv[1:]
pct=int(ARG[0]); spp=int(ARG[1]); OUT=os.path.abspath(ARG[2]); SEL=ARG[3]
SRC=open(os.path.join(HERE_,"still4.py")).read()
world=SRC[:SRC.index('hero=kit(')]
world=world.replace('c.tx.image=bpy.data.images.load(face(who,role,**expr))','c.role=role').replace('c.solve([0]); c.pose(0,pos,yaw,0,0); c.root.scale','c.root.scale')
# Pak Darto's bed (left) gets its flowers only at the end of the story
world=world.replace("def marigold(x,y,s):\n","FL_L=[]\ndef marigold(x,y,s):\n    _o=set(col.objects); _mg(x,y,s)\n    if x<0: FL_L.extend(set(col.objects)-_o)\ndef _mg(x,y,s):\n")
world=world.replace('batik=cloth("batik","#1f3f66","#d89a3c",11); sarung=cloth("sarung","#6a1e2c","#e8c070",8)',
    'a_,b_,c_,d_={"pak":("#1f3f66","#d89a3c","#6a1e2c","#e8c070"),"w1":("#2f7a3a","#e8e0b0","#283a6a","#90b0e0"),"w2":("#a8326a","#ffb0c8","#4a2c14","#d0a060")}[who]; batik=cloth("batik"+who,a_,b_,11); sarung=cloth("sar"+who,c_,d_,8)')
__file__=os.path.join(HERE_,"still4.py"); sys.argv=["x","100","8","/tmp/x.png"]; exec(world)
exec(SRC[SRC.index("# ---- sky with clouds"):SRC.index("sc.render.engine=")])
import numpy as np
FPS=24; END=62.4; N=int(END*FPS); T=np.arange(N)/FPS
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
# ---------- cast ----------
rest=dict(aRx=1.6,aRy=3.0,aLx=-1.6,aLy=3.0,fR=0,fL=0,eo=1,mo_smile=.6,mo_open=0,mo_teeth=1,brow=0,brow_lift=0,hop=0,slump=0,lean=0,tilt=0,look=0)
jono=kit("he","hero",(0,0,0),0,{},1.1); darto=kit("hand2","pak",(0,0,0),0,{},1.08); w1=kit("hand1","w1",(0,0,0),0,{},.95); w2=kit("hand2","w2",(0,0,0),0,{},.92)
_c=bpy.data.objects.new("tc2",bpy.data.cameras.new("tc2")); col.objects.link(_c); _k=emp(loc=(-30,-30,30))
CAST={"jono":(jono,"he"),"darto":(darto,"hand2"),"w1":(w1,"hand1"),"w2":(w2,"hand2")}
TOON={}
for n,(c,role) in CAST.items():
    old=set(col.objects); TOON[n]=TR.Toon(n,role,1.7,_k,_c,seed=len(n)*3,root=lambda f: Vector((0,0,0)))
    for o in set(col.objects)-old: o.hide_render=True
    c.keys={}
def K(n,t,**kw):
    d={**rest,**kw}; d["mo_wide"]=.55 if d["mo_smile"]<0 else .95; d["mo_teeth"]=1 if d["mo_smile"]>.55 else 0
    CAST[n][0].key(t*FPS,**d); TOON[n].key(t*FPS,**d)
happy=dict(mo_smile=1,mo_open=.4); laugh=dict(eo=0,mo_smile=1,mo_open=1,aLx=-.5,aRx=.5,aLy=2.5,aRy=2.5,fL=1,fR=1)
plant=dict(hop=-1.45,slump=1.1,aRx=1.5,aRy=1.5,aLx=-.7,aLy=1.7,fR=1,fL=1,eo=.7,mo_smile=.9,tilt=8)
# Jono, sentence by sentence
for t in (0,3.9): K("jono",t,**plant)
K("jono",4.6,aRx=1.3,aRy=4.6,fR=1,aLx=-2.6,aLy=4.6,**happy); K("jono",6.2,aRx=1.3,aRy=4.6,fR=1,aLx=-2.8,aLy=5.0,eo=.6,mo_smile=1)
K("jono",7.2,aRx=2.6,aRy=5.2,aLx=-1.2,aLy=2.8,**happy); K("jono",8.6,aRx=2.0,aRy=3.0)
K("jono",12.0,mo_smile=.5); K("jono",14.9,mo_smile=.5); K("jono",15.4,eo=.4,mo_smile=1); 
for j,t in enumerate((16.0,16.5,17.0,17.5)): K("jono",t,**{**plant,"aRy":1.5+(j%2)*.7})
K("jono",18.1,mo_smile=.7,look=-.6); K("jono",28.6,mo_smile=.9,aRx=2.4,aRy=3.8,fR=1); K("jono",30.6,mo_smile=.9,aRx=2.4,aRy=3.8,fR=1)
K("jono",43.0,aRx=2.0,aRy=4.0,fR=1,**happy); K("jono",46.0,aRx=2.3,aRy=4.6,fR=1,mo_smile=.8); K("jono",49.0,mo_smile=.9)
K("jono",49.7,aRx=1.0,aRy=4.4,aLx=-1.0,aLy=4.4,**happy); K("jono",52.6,aRx=1.1,aRy=4.8,aLx=-1.1,aLy=4.8,eo=.3,mo_smile=1,mo_open=.7)
K("jono",53.5,mo_smile=.2); K("jono",54.3,eo=1.3,brow_lift=1,mo_smile=-.5,mo_open=1,aRx=1.0,aRy=4.7,aLx=-1.0,aLy=4.7,fR=1,fL=1); K("jono",57.3,eo=1.3,mo_smile=-.5,mo_open=.9,brow_lift=1,aRx=1.0,aRy=4.7,aLx=-1.0,aLy=4.7,fR=1,fL=1)
K("jono",57.7,mo_smile=1,eo=.6,aRx=2.3,aRy=3.8,fR=1); K("jono",59.6,mo_smile=1,eo=.5,aRx=2.3,aRy=3.8,fR=1); K("jono",60.4,**laugh); K("jono",62.4,**laugh)
# Pak Darto
K("darto",0,**laugh); K("darto",4.6,mo_smile=1,mo_open=.5); 
for j in range(9): K("darto",9.0+j*.33,**{**laugh,"lean":(j%2)*9-3,"hop":-.3*(j%2)})
K("darto",12.0,aLx=-2.7,aLy=3.3,fL=1,mo_smile=1,eo=.7); K("darto",13.4,aLx=-2.7,aLy=4.0,fL=1,mo_smile=1,brow_lift=.6); K("darto",14.9,aLx=-2.4,aLy=3.2,mo_smile=1)
K("darto",18.1,mo_smile=.3); K("darto",20.6,eo=1.2,mo_smile=-.6,aRx=2.0,aRy=2.0,fR=1,brow=-.15,slump=.6); K("darto",23.4,eo=1.3,mo_smile=-.7,aRx=2.0,aRy=2.0,fR=1,slump=.6)
for j,t in enumerate((23.9,24.15,24.4,24.65,24.9)): K("darto",t,eo=1.3,brow_lift=1,mo_open=1,mo_smile=.1,aRx=1.0+(j%2)*.6,aLx=-1.0-(j%2)*.6,aRy=5.2,aLy=5.2,fR=1,fL=1,hop=.6*(j%2))
for j in range(11): K("darto",25.3+j*.28,aRx=1.6+(j%2)*1.0,aRy=2.6,fR=1,aLx=-1.0,aLy=3.0,mo_smile=-.7,slump=.4,eo=.8)
K("darto",28.6,mo_smile=-.5,slump=1,eo=.5); K("darto",53.0,mo_smile=1,aRx=1.2,aRy=3.6,fR=1); K("darto",57.3,mo_smile=1,aRx=1.2,aRy=3.6,fR=1)
K("darto",59.0,mo_smile=.3); 
for j,t in enumerate((59.9,60.25,60.6,60.95,61.3,61.7,62.4)): K("darto",t,aRx=.6+(j%2)*.45,aRy=5.5,fR=1,mo_smile=.2,eo=.5,tilt=10)
for n,ph in (("w1",0),("w2",1)):
    for j in range(16): K(n,j*.3+ph*.1,**{**laugh,"hop":.35*((j+ph)%2),"lean":((j+ph)%2)*8-4})
    K(n,62.4)
# ---------- voices ----------
wv=wave.open(os.path.join(HERE,"audio/jono.wav")); sr=wv.getframerate(); au=np.frombuffer(wv.readframes(wv.getnframes()),np.int16).astype(float)
rms=np.array([np.sqrt(np.mean(au[int(i*sr/FPS):int((i+1)*sr/FPS)]**2)+1) if int(i*sr/FPS)<len(au) else 0 for i in range(N)]); op=np.clip(rms/(np.percentile(rms,95)+1),0,1)
TALK={"darto":[(12.6,14.9)],"jono":[(57.7,59.4)]}
frames=list(range(N))
for n,(c,role) in CAST.items():
    c.solve(frames)
    for f in range(N):
        o=float(op[f]) if any(a<=f/FPS<=b for a,b in TALK.get(n,())) else 0
        TOON[n].talk[f]=dict(o=o,w=.5,t=.5 if o>.15 else 0,acc=0)
    TOON[n].solve(frames)
# ---------- props for each sentence ----------
def group(build):
    old=set(col.objects); build(); return list(set(col.objects)-old)
def show(g,on):
    for o in g: o.hide_render=not on
brown=mat("sakit","#a8782a","#6a4014",30,.7); aph=mat("kutu","#b8e020","#7a9a10",60,.4); black=mat("hitam","#0c0a08",rough=.3); wingm=mat("sayap","#dff0ff",rough=.05)
wingm.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value=.9
def curled(p,s):   # a crumpled, sick leaf
    v=[];f=[]
    for i in range(9):
        u=i/8-.5; curl=u*u*2.4
        for j,g in enumerate((-1,0,1)): v.append((p[0]+u*s,p[1]+g*s*.28*(1-u*u*3),p[2]+curl*s*.6+(abs(g))*s*.12+random.uniform(-.008,.008)))
    for i in range(8):
        for j in range(2): a=i*3+j; f.append((a,a+1,a+4,a+3))
    obj("cl",v,f,brown)
def sick():
    for _ in range(150):
        p=(random.uniform(-2.3,-1.0),random.uniform(-.8,1.6),random.uniform(.2,.6)); curled(p,random.uniform(.08,.16))
    curled((-.95,-1.05,.55),.55); curled((-1.25,-.95,.45),.4); curled((-.78,-.92,.38),.36)
    tube((-.98,-.98,0),(-.98,-.98,.55),.018,.012,leafs[2],6)
    for _ in range(150):
        u=random.uniform(-.25,.25); ball((-.95+u,-1.08+random.uniform(-.1,.08),.57+u*u*1.4+random.uniform(0,.02)),.012,aph,(1,1.4,.9),sub=1)
SICK=group(sick)
def healthy():
    for k_,(x,z) in enumerate(((.95,.55),(1.22,.45),(.78,.4))):
        o=box((x,-1.02,z-.3),(.015,.015,.6),leafs[2])
        for _ in range(9):
            p=Vector((x+random.uniform(-.2,.2),-1.05+random.uniform(-.1,.1),z+random.uniform(-.12,.1))); a=random.random()*6.28; u=Vector((math.cos(a),math.sin(a)*.5,random.uniform(-.3,.3)))*.12; w=Vector((0,.2,1)).cross(u).normalized()*.05
            obj("hl",[p+u,p+w,p-u,p-w],[(0,1,2,3)],leafs[k_%3])
HEAL=group(healthy)
def pods():
    for _ in range(170):
        p=(random.uniform(1.0,2.4),random.uniform(-1.0,1.4),random.uniform(.25,.6)); tube(p,(p[0]+random.uniform(-.03,.03),p[1],p[2]-random.uniform(.1,.17)),.024,.003,chili,8)
    for x,y in ((.62,-1.45),):
        tube((x,y,0),(x,y,.24),.2,.27,wood,20)
        for _ in range(90): a=random.random()*6.28; r=random.random()**.5*.22; p=(x+math.cos(a)*r,y+math.sin(a)*r,.26+random.random()*.08); tube(p,(p[0]+random.uniform(-.1,.1),p[1]+random.uniform(-.08,.08),p[2]+random.uniform(-.02,.05)),.022,.004,chili,8)
PODS=group(pods)
# helpful insects, modelled with legs and wings
def bug(kind,s):
    root=emp(); old=set(col.objects)
    if kind=="koksi":
        ball((0,0,.05),.1,mat("koksi","#d81808",rough=.12),(1,1.15,.72)); ball((0,-.11,.045),.05,black); box((0,.01,.122),(.006,.2,.006),black)
        for x,y in ((-.05,-.03),(.05,-.03),(-.055,.05),(.055,.05)): ball((x,y,.105),.019,black,(1,1,.55))
        for g in (-1,1): ball((g*.022,-.15,.06),.012,white)
    else:
        ym=mat("kuning"+kind,"#ffc400",rough=.3)
        for i,(y,r) in enumerate(((-.02,.05),(.035,.056),(.085,.052),(.13,.038),(.16,.022))):
            ball((0,y+(.03 if kind=="tawon" and i else 0),.06),r*(1 if kind=="lalat" else .82),ym if i%2 else black)
        ball((0,-.09,.07),.048,black)
        for g in (-1,1):
            ball((g*.032,-.12,.085),.027,mat("mata"+kind,"#8a2410" if kind=="lalat" else "#181008",rough=.05))
            ball((g*.09,.02,.11),.055,wingm,(1.6,.7,.06))
    for g in (-1,1):
        for y in (-.05,.02,.08): tube((g*.04,y,.04),(g*.13,y+.02,-.01),.006,.004,black,5)
    for o in set(col.objects)-old: o.parent=root
    root.scale=(s,)*3; return root
KOK=[bug("koksi",.42) for _ in range(4)]; LAL=[bug("lalat",.4) for _ in range(2)]; TAW=[bug("tawon",.36) for _ in range(2)]
APH_R=[ball((0,0,-9),.02,aph,(1,1.3,.9),sub=1) for _ in range(40)]
def text(body,size,color,glow=.6):
    cu=bpy.data.curves.new("t","FONT"); cu.body=body; cu.size=size; cu.align_x="CENTER"; cu.align_y="CENTER"; cu.extrude=size*.06; cu.bevel_depth=size*.035
    m=mat("tx"+body[:6]+str(size),color,rough=.4); b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value=lin(color); b.inputs["Emission Strength"].default_value=glow; cu.materials.append(m)
    o=bpy.data.objects.new("t",cu); col.objects.link(o); o.location=(0,0,-9)
    sh=bpy.data.objects.new("ts",cu.copy()); col.objects.link(sh); sh.data.materials[0]=black; sh.data.offset=size*.09; sh.parent=o; sh.location=(0,0,-size*.14)
    return [o,sh]
W_bln=text("SEBULAN\nKEMUDIAN",.3,"#ffffff"); W_uang=text("UANG HABIS!",.22,"#ffc400"); W_kok=text("KUMBANG KOKSI",.052,"#ffffff"); W_lal=text("LALAT PEMBURU",.048,"#ffffff"); W_taw=text("TAWON KECIL",.055,"#ffffff")
W_ref=text("TANAMAN\nREFUGIA",.28,"#ffd21f"); W_mkn=text("MAKANAN\n+ TEMPAT BERTEDUH",.042,"#ffffff"); W_panen=text("PANEN!",.34,"#ff5a1f"); W_haha=text("HAHAHA!",.25,"#ffffff"); W_q=text("?",.45,"#ffd21f")
# sprayer on Darto's back, mist and falling coins
tank=emp(); old=set(col.objects); tube((0,.22,-.02),(0,.22,.38),.14,.14,mat("tangki","#1858b8",rough=.25),20); ball((0,.22,.38),.14,bpy.data.materials["tangki"],(1,1,.4)); tube((.1,.2,0),(.42,-.25,.08),.012,.012,black,6); tube((.42,-.25,.08),(.62,-.55,.1),.01,.01,mat("kuningan","#c89a30",rough=.25),6)
for o in set(col.objects)-old: o.parent=tank
tank.parent=darto.torso
mist=mat("kabut","#e8f4ff",rough=.3); _b=mist.node_tree.nodes["Principled BSDF"]; _b.inputs["Alpha"].default_value=.3; _b.inputs["Emission Color"].default_value=lin("#e8f4ff"); _b.inputs["Emission Strength"].default_value=.35
MIST=[ball((0,0,-9),.02,mist,sub=1) for _ in range(90)]
coin=mat("koin","#ffc420",rough=.2); coin.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=1
COIN=[ball((0,0,-9),.07,coin,(1,.25,1),sub=2) for _ in range(12)]
def near(x,y,r=.06): return [o for o in col.objects if o.parent is None and (o.location.x-x)**2+(o.location.y-y)**2<r*r]
LAUNCH=[o for o in col.objects if o.type=="FONT" and "JUGA" in o.data.body]+near(.95,-.35,.05)+near(.95,-.38,.02)
BUCKET=near(.95,-1.15,.03)
def bigleaf():
    for dx,dz,s,a in ((0,.555,.5,0),(-.2,.45,.36,.9),(.22,.47,.34,-.8)):
        v=[];f=[]
        for i in range(11):
            u=i/10-.5; w=.34*s*math.cos(u*math.pi*.95)
            for g in (-1,0,1): v.append((.98+dx+u*s*math.cos(a),-1.04+g*w*.55+u*s*math.sin(a)*.3,dz+g*g*w*.25+u*u*s*.12))
        for i in range(10):
            for j in range(2): q=i*3+j; f.append((q,q+1,q+4,q+3))
        obj("bg",v,f,leafs[1],smooth=True)
    for _ in range(14): marigold(random.uniform(.72,1.26),random.uniform(-.93,-.82),random.uniform(1.5,1.9))
LEAF=group(bigleaf)
def penuh():
    for j in range(8):
        for i in range(5): put(PE,-2.3+i*.34+random.uniform(-.08,.08),-1.25+j*.36+random.uniform(-.08,.08),h=random.uniform(.5,.75))
    for _ in range(90):
        x,y,z=random.uniform(-2.3,-.9),random.uniform(-1.3,1.4),random.uniform(.34,.66); m=yellow if random.random()<.6 else orange
        ball((x,y,z),.05,m,(1,1,.55),sub=2); tube((x,y,0),(x,y,z),.007,.006,leafs[0],5)
FL_L.extend(group(penuh))
# ---------- shots ----------
def V(*a): return Vector(a)
SHOTS=[ # start, camera from, to, aim from, to, lens
 (0,(1.6,-6.4,2.2),(.3,-4.9,1.45),(0,0,1.1),(.1,0,1.15),32),
 (4.7,(.35,-3.7,1.2),(.05,-3.3,1.5),(.3,-.9,1.2),(.3,-.9,1.35),36),
 (8.9,(-1.1,-3.9,1.3),(-.8,-3.3,1.45),(-.5,-.3,1.25),(-.55,-.3,1.35),36),
 (12.0,(.5,-5.0,1.5),(.1,-4.4,1.45),(-.1,-.4,1.2),(-.15,-.4,1.2),34),
 (15.2,(.4,-4.0,1.7),(.9,-3.4,1.2),(.6,-1.0,.9),(.85,-1.0,.7),36),
 (18.0,(0,-6.0,2.6),(0,-5.0,1.7),(0,0,1.4),(0,0,1.2),30),
 (20.4,(-.5,-2.9,1.15),(-.85,-2.25,.9),(-.95,-1.0,.6),(-.95,-1.0,.55),44),
 (23.8,(-1.0,-3.6,1.3),(-.8,-3.2,1.5),(-.65,-.3,1.3),(-.65,-.3,1.4),36),
 (25.2,(.5,-4.6,1.6),(-.1,-4.0,1.4),(-.8,-.3,1.0),(-.85,-.3,1.0),34),
 (28.5,(.2,-4.6,1.6),(.7,-3.4,1.25),(.6,-.6,1.0),(.9,-.9,.75),36),
 (31.0,(.75,-2.3,1.0),(.95,-2.05,.95),(.95,-1.05,.62),(.95,-1.05,.62),50),
 (34.5,(1.5,-2.2,.95),(1.0,-1.95,.85),(1.0,-1.05,.55),(1.0,-1.05,.55),52),
 (38.5,(.85,-1.9,.95),(.95,-1.65,.82),(.98,-1.05,.6),(.98,-1.05,.6),55),
 (42.8,(0,-4.2,1.5),(.3,-6.3,2.7),(.4,0,1.1),(.2,0,1.0),32),
 (49.5,(.9,-4.2,1.5),(.5,-3.7,1.35),(.5,-.9,1.0),(.5,-.9,1.0),34),
 (53.4,(-.1,-4.0,1.5),(-.7,-5.0,1.9),(.1,-.4,1.2),(-.6,0,.85),32),
 (57.5,(.2,-4.6,1.5),(0,-4.1,1.45),(0,-.4,1.2),(0,-.4,1.2),34),
 (59.7,(-.55,-3.4,1.35),(-.65,-3.0,1.5),(-.55,-.3,1.25),(-.6,-.3,1.35),36),(END,None)]
def place(o,p,on=True):
    o.location=p; show([o,*o.children_recursive],on)
def word(w,p,on,s=1.0):
    o=w[0]; o.location=p; o.scale=(s,)*3; o.rotation_euler=co.rotation_euler; show(w,on)
def pop(t,a): return ease((t-a)/.22)*(1+.25*max(0,1-(t-a-.22)/.2) if t>a+.22 else 1)
_img={}
def img(p):
    if p not in _img: _img[p]=bpy.data.images.load(p)
    return _img[p]
BASE={"world":None}; skybg=sc.world.node_tree.nodes["Background"]
def scene_at(f):
    t=f/FPS; i=max(k for k in range(len(SHOTS)-1) if t>=SHOTS[k][0]); s=SHOTS[i]; u=ease((t-s[0])/(SHOTS[i+1][0]-s[0]))
    p=V(*s[1]).lerp(V(*s[2]),u); aim=V(*s[3]).lerp(V(*s[4]),u); p+=V(.012*math.sin(t*1.9),0,.01*math.sin(t*2.4))
    if 23.9<t<25: p+=V(.04*math.sin(t*50),0,.03*math.sin(t*43))
    co.location=p; co.rotation_euler=(aim-p).to_track_quat("-Z","Y").to_euler(); cam.lens=s[5]; cam.dof.focus_distance=(aim-p).length
    # blocking
    jp=V(.45,-.95,0)
    if t<4.2: jp=V(.62,-1.0,0)
    if 15.3<=t<18: jp=V(.75,-1.05,0)
    if 49.5<=t<53.4: jp=V(.22,-1.05,0)
    dp=V(-.68,-.25,0)
    if t<4.7: dp=V(-.72,.15,0)
    if 20.4<=t<23.8: dp=V(-.55,-.55,0)
    jonoo=not(20.4<=t<28.5) and not(31<=t<42.8); dart=not(15.3<=t<18) and not(28.5<=t<53.4)
    ph=t*6
    jono.pose(f,jp if jonoo else V(-300,0,0),.45 if t<4.2 or 15.3<=t<18 else (-.3 if (57.5<=t<60) else .08),0,0)
    darto.pose(f,dp if dart else V(-300,0,0),-.35 if 25.2<=t<28.5 else (.45 if 12<=t<15.3 or 57.5<=t<60 else .12),0,0)
    w1.pose(f,V(-1.6,1.1,0) if t<4.7 else V(-300,0,0),.3,0,0); w2.pose(f,V(1.45,1.5,0) if t<4.7 else V(-300,0,0),-.35,0,0)
    for n,(c,role) in CAST.items(): c.tx.image=img(F[(n,f)])
    show(SICK,20.3<=t<53.4); show(HEAL,31<=t<49.5); show(LEAF,28.5<=t<49.5); show(BUCKET,not 28.5<=t<49.5); show(PODS,t>=49.5); show(FL_L,t>=53.4); show(LAUNCH,t<15.3); show(tank.children,25.2<=t<28.5)
    # words
    up=co.matrix_world.to_quaternion() if False else None
    mid=p.lerp(aim,.82)
    word(W_haha,V(-.75,-.2,2.45+.04*math.sin(t*20)),9.0<=t<11.9 or 2.6<=t<4.6,pop(t,9.0 if t>5 else 2.6))
    word(W_bln,aim+V(0,-.4,1.15),18.1<=t<20.3,pop(t,18.1))
    word(W_uang,V(-.75,-.6,2.35),26.9<=t<28.4,pop(t,26.9))
    for k,cn in enumerate(COIN):
        q=t-26.9-k*.07; on=0<q<1.2 and t<28.5; place(cn,V(-.9+math.sin(k*2.4)*.45,-.7,2.1-1.6*q*q) if on else V(0,0,-9),on); cn.rotation_euler.z=t*9+k
    for k,m_ in enumerate(MIST):
        q=(t*2.2+k/90)%1; on=25.2<=t<28.5; a=k*2.4
        place(m_,V(-1.0-.75*q+math.cos(a)*.22*q,-.75-.35*q+math.sin(a*1.3)*.2*q,.92-.35*q*q+math.sin(a)*.18*q) if on else V(0,0,-9),on); m_.scale=(.5+1.6*q,)*3
    day=1.0
    if 25.2<=t<28.5: day=.45+.55*abs(math.cos((t-25.2)*math.pi/1.6))
    skybg.inputs["Strength"].default_value=1.5*day; sc.view_settings.exposure=.05-(1-day)*1.1
    # insects: fly in, then work on the flowers and the aphids
    leaf=V(.98,-1.07,.62)
    spots=[V(.86,-1.12,.66),V(1.16,-1.05,.55),V(.72,-1.02,.5),V(1.05,-1.18,.48),V(.98,-1.1,.74)]
    for k,b in enumerate(KOK):
        on=28.5<=t<49.5; arr=ease((t-31.0-k*.3)/1.4); start=leaf+V(-1.0+k*.5,.2,.9)
        pos=start.lerp(spots[k],arr) if t>=31 else start+V(.1*math.sin(t*4+k),0,.08*math.sin(t*5+k))
        if 38.5<=t<42.8 and k<2: pos=leaf+V(-.22+(t-38.5)*.09+k*.16,-.06,.0+.012*math.sin(t*22))
        place(b,pos,on); b.rotation_euler=(.55,0,1.57 if (38.5<=t<42.8 and k<2) else math.sin(t*.7+k*2)*1.2)
    for group_,base_ in ((LAL,V(1.12,-1.02,.82)),(TAW,V(.78,-1.0,.86))):
        for k,b in enumerate(group_):
            on=28.5<=t<49.5 and not(38.5<=t<42.8 and k>0)
            a=t*(2.2+k*.4)+k*2.1; arr=ease((t-32.0)/1.2)
            pos=base_+V(math.cos(a)*.22+(1-arr)*(-.9 if base_.x<1 else .9),math.sin(a*1.3)*.07,math.sin(a*2)*.07+k*.07)
            place(b,pos,on); b.rotation_euler=(.35,0,math.cos(a)*.9)
    for k,a_ in enumerate(APH_R):
        eaten=38.5+ (k/40)*3.2; on=28.5<=t<42.8 and t<eaten
        place(a_,leaf+V(-.2+.4*(k%10)/9,-.04-.02*(k//10),-.02+.02*math.sin(k)) if on else V(0,0,-9),on)
    word(W_kok,leaf+V(0,0,.21),31.2<=t<32.3,pop(t,31.2)); word(W_lal,leaf+V(0,0,.21),32.3<=t<33.4,pop(t,32.3)); word(W_taw,leaf+V(0,0,.21),33.4<=t<34.5,pop(t,33.4))
    word(W_mkn,leaf+V(0,0,.2),36.4<=t<38.4,pop(t,36.4))
    word(W_ref,V(.1,-.9,2.55),43.6<=t<49.3,pop(t,43.6)); word(W_panen,V(.35,-1.2,2.16),49.7<=t<52.8,pop(t,49.7)); word(W_q,dp+V(.45,-.2,2.35),60.0<=t,pop(t,60.0))
sc.render.engine="CYCLES"; c_=sc.cycles; c_.samples=spp; c_.use_denoising=True; c_.max_bounces=3; c_.transparent_max_bounces=8; c_.adaptive_threshold=.08; c_.diffuse_bounces=1; c_.glossy_bounces=1; sc.render.use_persistent_data=True
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=pct
os.makedirs(OUT,exist_ok=True)
if SEL.startswith("f:"): todo=[int(x) for x in SEL[2:].split(",")]
else: i_,n_=map(int,SEL.split("/")); todo=list(range(0,N,2))[i_::n_]
F={}
for n in CAST:
    r=TR.paint_faces([TOON[n]],todo,python=sys.executable)
    F.update(r)
for f in todo:
    scene_at(f); sc.render.filepath=os.path.join(OUT,"f%05d.png"%(f//2)); bpy.ops.render.render(write_still=True); print("frame",f,flush=True)
