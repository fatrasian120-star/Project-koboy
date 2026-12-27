import bpy, math, random, sys
from mathutils import Vector, noise
def lin(h): return tuple(((int(h[i:i+2],16)/255)/12.92 if int(h[i:i+2],16)<11 else (((int(h[i:i+2],16)/255)+.055)/1.055)**2.4) for i in (1,3,5))+(1,)
import os, wave, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
pct=int(sys.argv[1]); spp=int(sys.argv[2]); OUT=os.path.abspath(sys.argv[3]); SEL=sys.argv[4]
random.seed(5); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def mat(n,c,c2=None,sc_=3,rough=.3,bump=0,emit=0,sss=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links.new; b=N["Principled BSDF"]
    b.inputs["Roughness"].default_value=rough; b.inputs["Base Color"].default_value=lin(c)
    g=N.new("ShaderNodeNewGeometry")
    def nz(s):
        t=N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=s; t.inputs["Detail"].default_value=5; L(g.outputs["Position"],t.inputs["Vector"]); return t.outputs["Fac"]
    if c2:
        r=N.new("ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=.4; e[0].color=lin(c); e[1].position=.62; e[1].color=lin(c2); L(nz(sc_),r.inputs[0]); L(r.outputs[0],b.inputs["Base Color"])
    if bump:
        p=N.new("ShaderNodeBump"); p.inputs["Distance"].default_value=bump; L(nz(sc_*3),p.inputs["Height"]); L(p.outputs[0],b.inputs["Normal"])
    if emit: b.inputs["Emission Color"].default_value=lin(c); b.inputs["Emission Strength"].default_value=emit
    return m
def obj(v,f,m,smooth=True):
    me=bpy.data.meshes.new("m"); me.from_pydata(v,[],f); me.materials.append(m)
    for p in me.polygons: p.use_smooth=smooth
    o=bpy.data.objects.new("o",me); col.objects.link(o); return o
def ball(c,r,m,sq=(1,1,1),rot=(0,0,0),sub=4,j=0):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r)
    for v in bm.verts: v.co*=1+j*noise.noise(v.co*2.5/r+Vector(c))
    v=[x.co.copy() for x in bm.verts]; f=[[x.index for x in q.verts] for q in bm.faces]; bm.free()
    o=obj(v,f,m); o.location=c; o.scale=sq; o.rotation_euler=rot; return o
def opened(o,y):
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.y*o.scale.y+o.location.y<y],context="VERTS"); bm.to_mesh(o.data); bm.free(); return o
def tube(pts,rads,m,n=32,wav=0):
    v=[];f=[]; P=[Vector(p) for p in pts]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); q=d.to_track_quat("Z","Y")
        for k in range(n):
            a=6.283*k/n; r=rads[i]*(1+wav*noise.noise(Vector((math.cos(a)*2,math.sin(a)*2,i*.45))))
            v.append(p+q@Vector((math.cos(a)*r,math.sin(a)*r,0)))
    for i in range(len(P)-1):
        for k in range(n): a=i*n+k; b=i*n+(k+1)%n; f.append((a,b,b+n,a+n))
    return obj(v,f,m)
def bez(a,b,c,N=24): return [Vector(a)*(1-t)**2+Vector(b)*2*t*(1-t)+Vector(c)*t*t for t in (i/(N-1) for i in range(N))]
red=mat("cab","#e01c10","#b80c08",4,.18,.01); green=mat("stem","#4f8a1c","#2f5a10",9,.5,.02); white=mat("w","#ffffff",rough=.12); blk=mat("k","#0c0808",rough=.2)
dk=mat("mo","#3a0408",rough=.4); tg=mat("tg","#e06070",rough=.25); sweat=mat("sw","#8fdcff",rough=.05,emit=.3)
def emp(p=None,loc=(0,0,0)):
    o=bpy.data.objects.new("e",None); col.objects.link(o); o.parent=p; o.location=loc; return o
def adopt(old,p):
    for o in set(col.objects)-old-{p}:
        if o.parent is None: o.parent=p
def box(c,s,m,bev=.03):
    x,y,z=[v/2 for v in s]
    o=obj([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,False)
    o.location=c; md=o.modifiers.new("b","BEVEL"); md.width=bev; return o
def noodle(p,r,m):
    cu=bpy.data.curves.new("n","CURVE"); cu.dimensions="3D"; cu.bevel_depth=r; cu.use_fill_caps=True; cu.materials.append(m)
    sp=cu.splines.new("POLY"); sp.points.add(12); o=bpy.data.objects.new("n",cu); col.objects.link(o); o.parent=p; return o
def bend(o,a,j,b):
    a,j,b=Vector(a),Vector(j),Vector(b)
    for i,pt in enumerate(o.data.splines[0].points):
        t=i/12; q=a*(1-t)**2+j*2*t*(1-t)+b*t*t; pt.co=(q.x,q.y,q.z,1)
def text(s,m,size):
    cu=bpy.data.curves.new("t","FONT"); cu.body=s; cu.size=size; cu.align_x="CENTER"; cu.extrude=size*.1; cu.bevel_depth=size*.03; cu.materials.append(m)
    o=bpy.data.objects.new("t",cu); col.objects.link(o); return o
def nobj(o): o.visible_shadow=False; return o
def opened(o,f):
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data); M=o.location; S_=o.scale
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if f(Vector((v.co.x*S_.x,v.co.y*S_.y,v.co.z*S_.z))+M)],context="VERTS"); bm.to_mesh(o.data); bm.free(); return o
def lamp(pos,e,c,size=1.0):
    l=bpy.data.lights.new("l","POINT"); l.energy=e; l.color=lin(c)[:3]; l.shadow_soft_size=size; o=bpy.data.objects.new("l",l); col.objects.link(o); o.location=pos; return o
red=mat("cab","#e01c10","#b80c08",4,.18,.01); green=mat("stem","#4f8a1c","#2f5a10",9,.5,.02); white=mat("w","#ffffff",rough=.12); blk=mat("k","#0c0808",rough=.2)
dk=mat("mo","#3a0408",rough=.4); tg=mat("tg","#e06070",rough=.25); swm=mat("sw","#8fdcff",rough=.05,emit=.3)
flesh=mat("fl","#b83a48","#8c1e30",1.4,.22,.09); tongue=mat("tn","#e8707c","#c84a5c",3,.3,.03); enamel=mat("en","#fff6e2","#f1e2c0",6,.14)
yellow=mat("ye","#ffd21f",rough=.3,emit=1.5); txt=mat("tx","#ffffff",emit=.7); fire=mat("fi","#ff6a10",rough=.5,emit=1.1); nerve=mat("nv","#ffe040",rough=.3,emit=2)
# ===== table and plate in front of the mouth =====
wood=mat("wd","#8a5228","#5a3216",2.5,.45,.03); cer=mat("cer","#f4f1ea",rough=.12); rice=mat("rc","#f7f0dc",rough=.45,bump=.02)
def disc(c,r,h,m,n=48):
    v=[(c[0]+math.cos(6.283*i/n)*r*k,c[1]+math.sin(6.283*i/n)*r*k,c[2]+z) for z,k in ((0,.85),(h,1)) for i in range(n)]
    obj(v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))],m)
box((0,-9,-2.2),(8,4.6,.3),wood)
for x in (-3.6,3.6): box((x,-9,-3.8),(.35,.35,3),wood)
disc((0,-9,-2.05),1.7,.18,cer); disc((3,-8.6,-2.05),.6,.9,mat("gl","#d8a860",rough=.08))
for _ in range(260):
    a=random.random()*6.28; r=random.random()**.5*.9; ball((-2.4+math.cos(a)*r,-9+math.sin(a)*r,-1.95+(1-r)*.55+random.random()*.08),.085,rice,(1,2,1),(0,0,random.random()*3),sub=2)
ball((2,-9.9,-1.75),.45,mat("tahu","#e0a838","#b87a1c",5,.5,.04),(1.2,1,.7),j=.1)
for x,y in ((1.2,-10.2),(-1.3,-8.1),(.9,-8)): ball((x,y,-1.85),.22,green,(1.8,.7,.25))
kitch=mat("kw","#2f6a70","#27585e",1.2,.8)
box((0,-4.9,-4.6),(14,.3,3.6),wood)
spoon=emp(); o0=set(col.objects); ball((0,0,0),.75,mat("steel","#c8ccd4",rough=.2),(1,1.25,.22)); box((1.9,0,.0),(2.6,.2,.09),mat("st2","#c8ccd4",rough=.2)); adopt(o0,spoon)
lamp((-3,-12,1.5),600,'#ffe8c8',.8); lamp((3,-10,.5),220,'#ffb070',.8); lamp((0,-7,1.5),60,'#ff9080',.6)
# ===== mouth (y -3.5 .. 6) =====
ball((0,1.6,-2.2),2.0,tongue,(1.25,1.9,.55),j=.04,sub=5)
opened(ball((0,3.6,.4),3.9,flesh,(1,1.25,1),j=.07,sub=6),lambda p: p.y<.3 or (p.y>7 and p.x**2+(p.z-.2)**2<4))
up,low=emp(),emp()
for k in range(11):
    a=math.pi*k/10; x=math.cos(a)*2.55; y=-.1+math.sin(a)*1.6
    ball((x,y,2.0),.3,enamel,(.9,.75,1.45),sub=3).parent=up; ball((x,y,-1.55),.27,enamel,(.9,.75,1.15),sub=3).parent=low
    ball((x*1.06,y,2.45),.38,flesh,(1,.9,.7)).parent=up; ball((x*1.06,y,-1.95),.36,flesh,(1,.9,.7)).parent=low
lips=mat("lip","#c85058","#a83a46",3,.3,.02)
def ring(cy,rx,rz,r,m,cz=.2,n=60):
    tube([(math.cos(6.283*i/n)*rx,cy,cz+math.sin(6.283*i/n)*rz) for i in range(n+2)],[r]*(n+2),m,16)
ring(-1.7,3.5,3.0,.75,lips)
skinw=mat("face_wall","#f6e6d8","#efd8c8",.8,.6)
o=obj([(math.cos(6.283*i/64)*k*3.7,-1.55,.2+math.sin(6.283*i/64)*k*3.2) for k in (1,5) for i in range(64)],[(i,(i+1)%64,(i+1)%64+64,i+64) for i in range(64)],skinw)
jawlamp=lamp((-1.5,-.3,1.8),110,"#fff0e0",.5); lamp((1.8,3.5,1),90,"#ff6050",.5); hot=lamp((0,2,-.3),0,"#ff3010",.4)
NERVE=[]
for k in range(9):
    p=[(math.cos(k*.75-.3)*3.45,1.0,.4+math.sin(k*.75-.3)*3.3)]
    for i in range(5): q=Vector(p[-1]); p.append((q.x*.86+random.uniform(-.4,.4),q.y+.75,(q.z-.3)*.86+.3+random.uniform(-.4,.4)))
    NERVE.append(tube(p,[.05,.045,.04,.03,.02,.012],nerve,8))
FIRE=[nobj(ball((0,0,-30),.13,fire,(1,1,1.7),sub=2)) for _ in range(26)]
# ===== one tube path through oesophagus (6..27) and intestine (41..64) =====
def cen(y):
    if y<6: return Vector((0,y,.2))
    if y<28: return Vector((math.sin((y-6)*.3)*.9*min(1,(y-6)/5)*min(1,(28-y)/5),y,.2+math.sin((y-6)*.21)*.5*min(1,(28-y)/5)))
    if y<41: return Vector((0,y,.2))
    return Vector((math.sin((y-41)*.42)*1.5*min(1,(y-41)/5),y,.2+math.sin((y-41)*.29)*.7*min(1,(y-41)/6)))
eso_y=[6+i*.3 for i in range(74)]
eso=tube([cen(y) for y in eso_y],[2.2-.5*max(0,math.sin(y*2.1))**2 for y in eso_y],flesh,56,.1)
gut=mat("in","#e27a7a","#bc4858",2.2,.24,.05)
in_y=[40+i*.22 for i in range(112)]
intes=tube([cen(y) for y in in_y],[2.0-.55*max(0,math.sin(y*2.6))**4 for y in in_y],gut,48,.08)
base_in=np.empty(len(intes.data.vertices)*3); intes.data.vertices.foreach_get("co",base_in); base_in=base_in.reshape(-1,3)
for y in range(8,28,4): lamp(cen(y)+Vector((0,0,1.0)),90,"#ff8866",.3)
for y in range(43,66,4): lamp(cen(y)+Vector((-.6,0,.9)),80,"#ffb0a0",.3)
for _ in range(120):
    y=random.uniform(6,26); a=random.random()*6.28; ball(cen(y)+Vector((math.cos(a)*1.5,0,math.sin(a)*1.5)),random.uniform(.02,.06),swm,(1,2.6,1),sub=2)
gas=mat("gs","#c8e878",rough=.02,emit=.25); b=gas.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value=.95; b.inputs["IOR"].default_value=1.08
BUB=[(random.uniform(42,62),random.random()*6.28,random.uniform(.9,1.3),nobj(ball((0,0,-30),random.uniform(.06,.2),gas,sub=3))) for _ in range(60)]
# ===== stomach (27..41) =====
opened(ball((0,34,1.0),7.4,mat("stw","#c4564e","#8e2a2e",1.1,.25,.16),(1,1.05,1),j=.07,sub=6),lambda p: (p.y<29.5 or p.y>39) and p.x**2+(p.z-.2)**2<5.0)
for _ in range(110):
    a=random.uniform(-.3,3.45); y=random.uniform(30,39); r=random.uniform(5.6,6.3); ball((math.cos(a)*r,y,1+math.sin(a)*r),random.uniform(.2,.55),flesh,(1,1,.7),j=.2,sub=3)
acid=mat("ac","#b6c81c","#6f8a08",1.2,.04,.12,emit=.12)
n=70; AX=np.linspace(-7,7,n+1); AY=np.linspace(29,39,n+1)
ac=obj([(x,y,-1.6) for y in AY for x in AX],[(a,a+1,a+n+2,a+n+1) for j in range(n) for i in range(n) for a in [j*(n+1)+i]],acid)
BB=[nobj(ball((random.uniform(-3.5,3.5),random.uniform(30,38),-1.6),random.uniform(.05,.2),mat("bb%d"%i,"#e8f060",rough=.05,emit=.25),sub=3)) for i in range(60)]
for _ in range(45): ball((random.uniform(-3,3),random.uniform(31,37),-1.55),.08,rice,(1,2.2,1),(0,0,random.random()*3),sub=2)
def food(c,m,sq):
    r=emp(loc=c); o0=set(col.objects); ball((0,0,0),.55,m,sq,j=.08)
    for g in (-1,1):
        ball((g*.18,-.5,.14),.12,white,(1,.6,1.1)); ball((g*.18,-.575,.13),.055,blk,(1,.5,1.1))
    tube(bez((-.16,-.55,-.1),(0,-.6,-.27),(.16,-.55,-.1),10),[.028]*10,blk,8); adopt(o0,r); return r
NASI=food((-1.55,35.2,-1.2),rice,(1.1,.95,.9)); TAHU=food((1.6,35.0,-1.25),mat("th2","#e8b040","#c08820",5,.5,.04),(1.05,.95,.85))
lamp((-2.5,31,3),420,"#fff0e0",.8); lamp((0,38,3),500,"#ff8060",.8); lamp((0,34,-.8),40,"#c8ff30",2)
# ===== chili, the hero =====
CH=emp(); o0=set(col.objects)
spine=bez((.28,0,-.85),(-.18,0,-.35),(0,0,.65),30)
tube(spine,[.04+.36*math.sin(min(1,i/29*1.12)*math.pi*.5)**1.1*(1 if i<27 else (30-i)/3.6) for i in range(30)],red,40)
ball((0,0,.66),.2,green,(1,1,.45)); tube(bez((0,0,.68),(0,0,.95),(.22,0,1.05),10),[.055]*10,green,12)
EYE=[];PUP=[];BROW=[]
for g in (-1,1):
    EYE.append(ball((g*.13,-.34,.27),.115,white,(1,.6,1.15))); PUP.append(ball((g*.12,-.418,.26),.05,blk,(1,.5,1.1)))
    BROW.append(box((g*.135,-.385,.44),(.2,.04,.045),blk,.01))
mouth=ball((0,-.36,-.02),.13,dk,(1,.45,.9)); tng=ball((0,-.405,-.07),.07,tg,(1.1,.4,.55)); teeth=ball((0,-.4,.055),.055,white,(1.7,.35,.35))
SW=[ball((x,-.25,z),.05,swm,(1,1,1.6)) for x,z in ((-.45,.6),(.48,.42),(-.52,.25))]
adopt(o0,CH)
ARM=[(noodle(CH,.034,blk),ball((0,0,0),.078,blk)) for _ in (0,1)]; LEG=[(noodle(CH,.037,blk),ball((0,0,0),.092,blk,(1,1.5,.6))) for _ in (0,1)]
for a_,h_ in ARM+LEG: h_.parent=CH
# ===== the eater runs to the toilet (y 80) =====
tile=mat("tl","#3a9a9a","#2c8080",5,.25); ground=mat("gr","#5c8a2a","#7aa83a",1.5,.8,.08); soil=mat("so","#b07848","#946036",2,.85,.05)
box((0,82,-2.6),(40,22,.4),ground); box((0,80,-2.36),(30,2.6,.1),soil)
for x in (2.0,4.6): box((x,81.8,-.6),(.25,.25,3.6),wood)
box((3.3,82.9,-.6),(2.7,.2,3.6),tile); box((2.0,82.35,-.6),(.2,1.2,3.6),tile); box((4.6,82.35,-.6),(.2,1.2,3.6),tile); box((3.3,82.2,1.35),(3.3,2,.25),mat("roof","#b84a2c","#8c3420",6,.6,.04))
door=emp(loc=(2.15,81.65,-.6)); d_=box((1.15,0,0),(2.3,.14,3.4),wood); d_.parent=door
ball((5.0-3.1,-.0,0),.1,yellow).parent=door; col.objects[-1].location=(2.0,-.14,0)
wc=text("WC",txt,.6); wc.location=(3.3,81.3,1.55); wc.rotation_euler=(math.pi/2,0,0)
for x in (-8,-5.5,7,9.5,12,-11): 
    tube([(x,86,-2.4),(x+.3,86,1.6)],[.25,.15],wood,10)
    for _ in range(14): ball((x+random.uniform(-1,1.4),86+random.uniform(-.6,.6),1.6+random.uniform(-.4,1.2)),random.uniform(.5,.85),green,j=.25,sub=3)
for x in [i*.5 for i in range(-22,3)]: box((x,83.5,-1.8),(.12,.12,1.2),mat("bm%d"%int(x*2+99),"#d4a84e",rough=.6))
for _ in range(500):
    x=random.uniform(-9,9); y=random.uniform(73,83)
    if abs(y-80)>1.5 and not(1.8<x<4.8 and y>81): tube([(x,y,-2.4),(x+random.uniform(-.15,.15),y,-2.4+random.uniform(.15,.4))],[.035,.003],green,5)
sl=bpy.data.lights.new("s","SUN"); sl.energy=0; sl.color=(1,.9,.72); so=bpy.data.objects.new("s",sl); col.objects.link(so); so.rotation_euler=(math.radians(48),0,math.radians(-30))
def headface():
    m=bpy.data.materials.new("face"); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links.new; b=N["Principled BSDF"]; b.inputs["Roughness"].default_value=.8
    tc=N.new("ShaderNodeTexCoord"); mp=N.new("ShaderNodeMapping"); sp=N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp.inputs[0])
    uv=N.new("ShaderNodeCombineXYZ")
    for a,o in (("X","X"),("Z","Y")):
        mm=N.new("ShaderNodeMath"); mm.operation="MULTIPLY_ADD"; mm.inputs[1].default_value=1/(4*.62); mm.inputs[2].default_value=.5; L(sp.outputs[a],mm.inputs[0]); L(mm.outputs[0],uv.inputs[o])
    t=N.new("ShaderNodeTexImage"); t.extension="CLIP"; t.image=bpy.data.images.load(os.path.join(HERE,"tex/muka_panik.png")); L(uv.outputs[0],t.inputs["Vector"])
    mx=N.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.inputs[6].default_value=lin("#f7ece2"); L(t.outputs["Alpha"],mx.inputs[0]); L(t.outputs["Color"],mx.inputs[7]); L(mx.outputs[2],b.inputs["Base Color"]); L(mx.outputs[2],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=.15
    return m
MAN=emp(); o0=set(col.objects)
ball((0,0,1.15),.62,headface(),(1,.86,1.04),sub=5); ball((0,0,1.72),.45,mat("peci","#141218",rough=.6),(1.05,.9,.55))
tube([(0,0,-.55),(0,0,-.1),(0,0,.4),(0,0,.55)],[.44,.42,.45,.2],mat("shirt","#f4efe0",rough=.8),32)
tube([(0,0,-1.05),(0,0,-.5)],[.46,.42],mat("sar","#0f6a46","#1c8a5c",12,.8),32)
adopt(o0,MAN)
MA=[(noodle(MAN,.065,blk),ball((0,0,0),.12,blk)) for _ in (0,1)]; ML=[(noodle(MAN,.075,blk),ball((0,0,0),.15,blk,(1,1.6,.6))) for _ in (0,1)]
for a_,h_ in MA+ML: h_.parent=MAN
# ===== 3D words =====
W_pedas=text("PEDAS!",fire,.75); W_kru=text("KRUYUK!",yellow,.6); W_bang=text("!!",mat("rd","#ff2a1a",emit=1),.9); W_halo=text("Halo!",txt,.42)
# ===== timeline =====
FPS=24; END=37.0; N=int(END*FPS)
wv=wave.open(os.path.join(HERE,"audio/cabai.wav")); sr=wv.getframerate(); au=np.frombuffer(wv.readframes(wv.getnframes()),np.int16).astype(float)
rms=np.array([np.sqrt(np.mean(au[int(i*sr/FPS):int((i+1)*sr/FPS)]**2)+1) if int(i*sr/FPS)<len(au) else 0 for i in range(N)])
op=np.clip(rms/(np.percentile(rms,95)+1),0,1)
T=np.arange(N)/FPS
def track(keys,s=6):
    k=np.array(keys,float); a=[np.interp(T,k[:,0],k[:,i]) for i in range(1,k.shape[1])]
    g=np.exp(-.5*(np.arange(-3*s,3*s+1)/s)**2); g/=g.sum()
    return np.stack([np.convolve(np.pad(v,3*s,mode="edge"),g,"valid") for v in a],1)
# chili position (x,y,z), facing handled separately
CP=track([(0,0,-9,-.85),(3.9,0,-9,-.85),(4.7,0,-5.5,.6),(5.5,0,-.6,.6),(6.3,0,.7,.15),(16.4,0,.7,.15),(17.2,0,5,.25),(19.9,.5,25,.3),(21.0,.1,33.6,-.55),(26.0,.1,33.8,-.55),(26.6,0,36.5,.3),(28.4,0,46,.2),(33.6,0,52,.2),(35,0,55,.2),(37,0,57,.2)],5)
def cpos(f):
    p=Vector(CP[f]); t=f/FPS
    if 17<t<20.6 or 26.6<t: p=Vector((cen(p.y).x+p.x*.3,p.y,cen(p.y).z-.1))
    return p
# camera (x,y,z) and target, relative to nothing: one unbroken flight
CAM=[(0,(0,-14.2,.4),(0,-9,-1.0)),(2.2,(-.6,-13,.0),(0,-9,-.8)),(4.0,(.5,-13.2,.6),(0,-9,-.6)),(5.0,(0,-9,1.0),(0,-4,.3)),(6.0,(0,-4.4,.6),(0,.6,0)),(7.8,(-.5,-4.2,.5),(0,.7,.0)),
     (8.6,(0,-4.6,.6),(0,.7,0)),(10.7,(.3,-3.6,.4),(0,.7,0)),(12.3,(.9,-4.0,.9),(0,1.0,.2)),(14.6,(-.9,-4.3,.8),(0,1.2,.2)),(16.4,(0,-3.8,.6),(0,1.4,.1)),
     (17.3,(0,1.0,.8),(0,7,.3)),(19.2,(cen(18).x,18,.8),(cen(23).x,23,.2)),(20.5,(0,28.3,1.4),(0,34,-.6)),(22,(-1.6,29.4,1.3),(0,34,-.7)),(23.6,(1.0,29.2,.7),(0,34.4,-.8)),(25.9,(-.4,30,.5),(0,34.5,-.8)),
     (26.8,(0,32.5,.9),(0,38,.2)),(28.4,(cen(42.3).x,42.3,cen(42.3).z+.3),(cen(46.5).x,46,.2)),(30,(cen(43.3).x-.3,43.3,cen(43.3).z+.5),(cen(46.8).x,46.3,.1)),(32,(cen(48).x+.4,48,.6),(cen(51.5).x,51.3,.1)),(33.4,(cen(49.5).x,49.5,.5),(cen(53).x,53,.2)),
     (34.2,(0,66,.3),(0,80,-.2)),(34.6,(-1.5,72,.3),(-1.5,80,-.6)),(35.4,(1.0,72.5,.2),(1.8,80.5,-.6)),(37,(2.6,73.2,.4),(3.1,81,-.4))]
CK=track([(k[0],*k[1],*k[2]) for k in CAM],5)
# jumps inside light flashes: keep them sharp
for f in range(N):
    if T[f]>=34.0:
        k=np.array([(c[0],*c[1],*c[2]) for c in CAM if c[0]>=34.2]); CK[f]=[np.interp(T[f],k[:,0],k[:,i]) for i in range(1,7)]
cam=bpy.data.cameras.new("c"); cam.lens=26; cam.dof.use_dof=True; cam.dof.aperture_fstop=1.8
co=bpy.data.objects.new("c",cam); col.objects.link(co); sc.camera=co
wd=bpy.data.worlds.new("w"); sc.world=wd; wd.use_nodes=True; bg=wd.node_tree.nodes["Background"]
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def pulse(t,a,b): return 1 if a<=t<b else 0
def place(o,p,show=True,s=1.0):
    o.location=p; o.scale=(s,s,s); o.hide_render=not show
def scene_at(f):
    t=f/FPS; o_=float(op[f]); p=cpos(f)
    camp=Vector(CK[f,:3]); aim=Vector(CK[f,3:])
    sh=(.09 if 10.6<t<12.1 else 0)+(.07 if 32.2<t<33.7 else 0)+(.05 if 8.6<t<10.4 else 0)
    camp+=Vector((math.sin(t*53)*sh+math.sin(t*1.7)*.03,0,math.sin(t*47)*sh*.6+math.sin(t*2.3)*.025))
    co.location=camp; co.rotation_euler=(aim-camp).to_track_quat("-Z","Y").to_euler(); cam.dof.focus_distance=max(1,(p-camp).length if t<34 else (aim-camp).length)
    # chili body
    talk=o_>.12; bite=0.0
    if 8.5<t<10.4: bite=max(0,math.sin((t-8.5)*math.pi*2.1))
    hop=abs(math.sin(t*9))*.05*o_
    CH.location=p+Vector((0,0,hop)); s=1.05 if t<17 else .95
    CH.scale=(s*(1+bite*.18),s,s*(1-bite*.3))
    spin=(t-17)*6.0 if 17<t<20.3 else 0
    lean=-.25 if t<16.5 else .2*math.sin(t*2.2)
    dance=1 if 28.6<t<33.8 else 0
    CH.rotation_euler=(-1.1*math.sin(min(1,max(0,(t-17)/3.3))*math.pi) if 17<t<20.3 else 0,lean+dance*.35*math.sin(t*9)+spin*.0,math.sin(spin)*.9 if 17<t<20.3 else .12*math.sin(t*1.4))
    scared=(4.0<t<12.2) or (16.6<t<21.6)
    mo=o_*1.1+(.9 if scared and not talk else 0)*.7+(.8 if 17<t<20 else 0)
    mouth.scale=(1,.45,max(.12,min(1.3,mo))); tng.hide_render=mo<.35; teeth.location.z=-.02+.11*min(1.2,mo)*.62; teeth.hide_render=mo<.3
    mouth.location.z=-.02-.03*min(1,mo)
    blink=(t%3.1)<.1
    brow=-.45 if 28.4<t<34 else (.4 if scared else .05)
    for i,g in enumerate((-1,1)):
        EYE[i].scale=(1,.6,.12 if blink else (1.3 if scared else 1.05)); PUP[i].scale=(1,.5,.12 if blink else 1.1)
        PUP[i].location=(g*.12+.025*math.sin(t*1.3),-.418,.26+.012*math.sin(t*2.1))
        BROW[i].rotation_euler.y=g*brow; BROW[i].location.z=.45+(.04 if scared else 0)
    for i,d in enumerate(SW): d.hide_render=not scared; d.location.z=(.6,.42,.25)[i]-((t*1.3+i*.3)%1)*.18
    # limbs: what the chili is doing in each sentence
    for i,g in enumerate((-1,1)):
        hx,hz=g*.72,-.15
        if t<2.3 and g>0: hx,hz=.75+.14*math.sin(t*11),.62                      # waves hello
        elif 2.3<=t<4.0: hx,hz=g*.32,.1                                          # hands on cheeks, worried
        elif 4.0<=t<12.2: hx,hz=g*.82,.55+.18*math.sin(t*17+i*2)                  # flails
        elif 12.2<=t<16.5: hx,hz=(g*.95,.55+.05*math.sin(t*5)) if g>0 else (-.6,-.2)   # points at the nerves
        elif 16.5<=t<20.8: hx,hz=g*.7,.95+.1*math.sin(t*20+i)                     # whee
        elif 20.8<=t<23.2: hx,hz=g*.85,.45+.3*math.sin(t*12+i*3)                  # splashing
        elif 23.2<=t<25.2: hx,hz=g*.95,.35 if (g<0)==(t<24.2) else -.2           # points: rice, tofu
        elif 25.2<=t<26.4 and g>0: hx,hz=.8+.16*math.sin(t*13),.68               # hello friends
        elif dance: hx,hz=g*.8,.35+.55*math.sin(t*9+i*math.pi)
        sh_=(g*.3,0,.03); h=(hx,-.18,hz); bend(ARM[i][0],sh_,((sh_[0]+hx)/2+g*.22,-.05,(sh_[2]+hz)/2-.18),h); ARM[i][1].location=h
        run=1 if (16.6<t<20.8 or 26.4<t<28.4) else 0
        fx=g*.3+(.1*math.sin(t*9) if dance else 0); fz=-1.1+(max(0,math.sin(t*9+i*math.pi))*.3 if dance else 0)+run*.22*math.sin(t*16+i*3)
        ft=(fx,-.1-run*.2*math.sin(t*16+i*3),fz); bend(LEG[i][0],(g*.1,0,-.55),(g*.45,-.15,-.78),ft); LEG[i][1].location=ft
    # spoon carries him in
    sp=p+Vector((.05,0,-1.22*s)) if t<5.6 else Vector((0,-5.5,-.75)).lerp(Vector((6,-7,-2)),ease((t-5.6)/.8))
    spoon.location=sp; spoon.hide_render=t>6.4
    for c_ in spoon.children: c_.hide_render=t>6.4
    # mouth: teeth, heat, nerves
    up.location.z=-bite*.75; low.location.z=bite*.55
    heat=ease((t-10.6)/.4)*(1-ease((t-16.2)/.8)); hot.data.energy=heat*(130+90*math.sin(t*18))
    jawlamp.data.energy=5 if 5.6<t<6.6 else 110
    for k,n_ in enumerate(NERVE): n_.hide_render=not(12.4<t<16.6 and (t-12.4)*7>k*.8 and math.sin(t*14+k*2)>-.55)
    for k,fl_ in enumerate(FIRE):
        q=(t*1.5+k*.137)%1; a=k*2.4
        place(fl_,p+Vector((math.cos(a)*(.55+.3*q),math.sin(a)*.3,-.6+1.9*q)),10.6<t<16.4,(1-q)*1.0+.1)
    # stomach
    v=ac.data.vertices; X,Y=np.meshgrid(AX,AY); splash=math.exp(-max(0,t-20.9)*2.2)*(t>20.9)
    d=np.hypot(X-.1,Y-33.6); Z=-1.6+.11*np.sin(X*2.2+t*3+Y)+.07*np.sin(Y*3-t*4)+splash*.7*np.sin(d*5-t*14)*np.exp(-d*.6)
    v.foreach_set("co",np.stack([X,Y,Z],2).ravel()); ac.data.update()
    for k,b_ in enumerate(BB): q=(t*.6+k*.173)%1; b_.location.z=-1.65+.25*q; b_.scale=(1-q*.5,)*3
    for k,fd in enumerate((NASI,TAHU)): fd.location.z=(-1.2,-1.25)[k]+.1*math.sin(t*2.4+k*2); fd.rotation_euler=(0,.1*math.sin(t*1.8+k),(-.25,.25)[k]+(.2*math.sin(t*9) if 25.3<t<26.2 else 0))
    # intestine squeezes, faster once he misbehaves
    if t>26:
        sp_=4 if t<29.8 else 11; amp=ease((t-28.3)/1)*.22
        cy=base_in[:,1]; cx=np.array([cen(y).x for y in cy[::48]]).repeat(48); cz=np.array([cen(y).z for y in cy[::48]]).repeat(48)
        k_=1-amp*np.maximum(0,np.sin(cy*1.5-t*sp_))**2
        q=base_in.copy(); q[:,0]=cx+(q[:,0]-cx)*k_; q[:,2]=cz+(q[:,2]-cz)*k_; intes.data.vertices.foreach_set("co",q.ravel()); intes.data.update()
    for y,a,r,o in BUB:
        yy=y+((t*(.3 if t<32 else 1.6))%3); o.location=cen(yy)+Vector((math.cos(a+t*.4)*r,0,math.sin(a+t*.4)*r)); o.hide_render=t<28 or (t<31.9 and r<1.05); o.scale=(1.6,)*3 if 32<t<33.8 else (1,1,1)
    # outside: run to the toilet
    out=t>=34.05
    bg.inputs["Color"].default_value=lin("#8fd0f4") if out else lin("#140204"); bg.inputs["Strength"].default_value=.95 if out else 1; sl.energy=3.6 if out else 0
    u=max(0,min(1,(t-34.1)/1.45)); x=-4.6+7.9*u; MAN.location=(x,80.0+ease((t-35.3)/.35)*2.2,-.85+abs(math.sin(t*13))*.18*(u<1))
    MAN.rotation_euler=(0,.2 if u<1 else 0,0)
    door.rotation_euler.z=-1.9*(1-ease((t-35.65)/.18))
    for i,g in enumerate((-1,1)):
        sh_=(g*.35,0,.3); h=(g*.14,-.55,-.12+.05*math.sin(t*20+i)); bend(MA[i][0],sh_,(g*.85,-.2,-.15),h); MA[i][1].location=h    # holds his belly
        ph=t*13+i*math.pi; ft=(g*.2+math.sin(ph)*.45*(u<1),-.1,-1.55+max(0,math.cos(ph))*.45*(u<1)); bend(ML[i][0],(g*.2,0,-.95),(g*.32+.2,-.1,-1.25),ft); ML[i][1].location=ft
    for c_ in [MAN,*MAN.children]: c_.hide_render=not out or t>35.82
    face=co.rotation_euler
    place(W_halo,p+Vector((.65,-.3,1.0)),25.3<t<26.2); W_halo.rotation_euler=face
    place(W_pedas,Vector((0,-.6,1.45)),10.7<t<12.1,.72+.15*max(0,math.sin(t*16))); W_pedas.rotation_euler=face
    place(W_kru,camp.lerp(aim,.75)+Vector((0,0,1.0+.05*math.sin(t*30))),32.4<t<33.8,.34+.05*math.sin(t*22)); W_kru.rotation_euler=face
    place(W_bang,Vector((x,79.6,1.6)),34.1<t<35.5); W_bang.rotation_euler=face
    sc.view_settings.exposure=.25+2.8*max(0,1-abs(t-34.08)/.38)-1.6*max(0,1-abs(t-5.95)/.35)
    bpy.context.view_layer.update()
sc.render.engine="CYCLES"; c=sc.cycles; c.samples=spp; c.use_denoising=True; c.max_bounces=6; sc.render.use_persistent_data=True
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=pct
sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"
os.makedirs(OUT,exist_ok=True)
if SEL.startswith("f:"): todo=[int(x) for x in SEL[2:].split(",")]
else: i_,n_=map(int,SEL.split("/")); todo=list(range(0,N,2))[i_::n_]
for f in todo:
    scene_at(f); sc.render.filepath=os.path.join(OUT,"f%05d.png"%(f//2)); bpy.ops.render.render(write_still=True); print("frame",f,flush=True)
