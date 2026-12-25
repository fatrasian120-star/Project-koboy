import bpy, sys, os, math, random, wave
import numpy as np
from mathutils import Vector, Matrix, noise
HERE=os.path.dirname(os.path.abspath(__file__))
pct=int(sys.argv[1]); spp=int(sys.argv[2]); OUT=os.path.abspath(sys.argv[3]); SEL=sys.argv[4]
S0=os.path.join(HERE,"kit/rick-match/stories/01-salted-cows"); sys.path[:0]=[os.path.join(S0,"rig"),S0,os.path.join(S0,"../../kit2")]
import toonrig as TR
random.seed(7); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection; lin=TR.hexlin
src=open(os.path.join(HERE,"scene.py")).read()
def cut(a,b): i=src.index(a); return src[i:src.index(b,i)]
exec(cut("def mat(","ink=TR.ink_mat()"))
exec(cut("def obj(","def height("))
def height(x,y): return noise.noise(Vector((x*.25,y*.25,0)))*.06*(1 if y>12 else .15)
exec("from mathutils import Matrix\n"+cut("def pmat(","def smooth(")+cut("def smooth(","def pathx("))
exec(cut("def clump(","n_=0"))
exec(cut("def rock_me(","for _ in range(900):"))
exec(cut("wm=[pmat(","# fence:"))
exec(cut("bark=pmat(","for x,y,s in ((4.4"))
# ================= WORLD =================
def recolor(ms,pairs):
    for m,(a,b) in zip(ms,pairs):
        r=next(n for n in m.node_tree.nodes if n.type=="VALTORGB").color_ramp.elements; r[0].color=lin(a); r[-1].color=lin(b)
recolor(gm,(("#2f6416","#6fae22"),("#57891a","#b0cc3a"),("#3c7a1c","#86bd30")))
recolor(lv,(("#1f5418","#3f8a24"),("#356e14","#72a82a"),("#4a7c18","#a6bc36")))
dirt=pmat("dirt",[(.33,"#6e3f22"),(.5,"#a86a3c"),(.68,"#d09a66")],1.7,bump=1,bdist=.06,haze=False)
turf=pmat("turf",[(.36,"#2c5616"),(.5,"#4f8220"),(.66,"#93b034")],.8,bump=.9,bdist=.07)
def roadd(x,y):
    w=.25*noise.noise(Vector((x*1.3,y*1.3,5)))
    d=abs(y-.3-.15*math.sin(x*.5))-1.0-w
    if -1.5<x<2.5: d=min(d,abs(y-1.6)-1.4-w)
    d=min(d,math.hypot(x-7.3,y-.8)-1.7-w,math.hypot(x-12,y-4.6)-1.3-w)
    return d
xs=np.concatenate([np.linspace(-60,-12,60),np.linspace(-12,22,520),np.linspace(22,70,60)]); ys=np.concatenate([np.linspace(-14,-4,30),np.linspace(-4,8,200),np.linspace(8,120,90)])
nx,ny=len(xs),len(ys); RIV=(5.8,7.9)
def ground_z(x,y):
    z=height(x,y); c=(RIV[0]+RIV[1])/2; hw=(RIV[1]-RIV[0])/2
    z-=.35*max(0,1-((y-c)/(hw+.25))**4)
    return z
vs=[(x,y,ground_z(x,y)) for y in ys for x in xs]
fs=[(a,a+1,a+nx+1,a+nx) for j in range(ny-1) for i in range(nx-1) for a in [j*nx+i]]
g=obj("ground",vs,fs,dirt,smooth=True)
at=g.data.attributes.new("grass","FLOAT","POINT")
at.data.foreach_set("value",np.array([smooth(-.2,.2,roadd(x,y)) if -15<x<30 else 1.0 for x,y,z in vs],dtype=np.float32))
nt=dirt.node_tree; N_=nt.nodes; bs=N_["Principled BSDF"]; s0=bs.inputs["Base Color"].links[0].from_socket
s1=turf.node_tree.nodes
rp=N_.new("ShaderNodeValToRGB"); e=rp.color_ramp.elements; e[0].position=.36; e[0].color=lin("#2c5616"); e[1].position=.66; e[1].color=lin("#93b034")
nz=N_.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=1.1; nz.inputs["Detail"].default_value=8; nt.links.new(N_["Mapping"].outputs[0],nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"],rp.inputs[0])
an=N_.new("ShaderNodeAttribute"); an.attribute_name="grass"; mx=N_.new("ShaderNodeMix"); mx.data_type="RGBA"
nt.links.new(an.outputs["Fac"],mx.inputs[0]); nt.links.new(s0,mx.inputs[6]); nt.links.new(rp.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],bs.inputs["Base Color"])
n_=0
while n_<6500:
    x=random.uniform(-12,24); y=random.triangular(-4,16,0)
    if roadd(x,y)<0 or RIV[0]-.15<y<RIV[1]+.15: continue
    n_+=1; inst(random.choice(clumps),(x,y,ground_z(x,y)-.01),random.uniform(.55,1.25))
petal=[pmat("pt%d"%i,[(.4,c),(.6,c)],3,bump=0) for i,c in enumerate(("#ffd21f","#ff5a8a","#ffffff","#ff7a1a"))]
fl=[clump(m,10,.06,.14,.09,.022) for m in petal]
for _ in range(420):
    x=random.uniform(-10,20); y=random.uniform(-3.5,5.4)
    if roadd(x,y)>.05: inst(random.choice(fl),(x,y,ground_z(x,y)))
for _ in range(1300):
    x=random.uniform(-6,18); y=random.gauss(.3,.8); s=random.uniform(.008,.03)
    o=inst(random.choice(rocks),(x,y,ground_z(x,y)+s*.2),s); o.scale.z=s*.6
# river
water=mat("river","#1f7f8c",rough=.03)
rx=np.linspace(-40,50,720); ry=np.linspace(RIV[0],RIV[1],12); rn=len(rx)
river=obj("river",[(x,y,-.1) for y in ry for x in rx],[(a,a+1,a+rn+1,a+rn) for j in range(11) for i in range(rn-1) for a in [j*rn+i]],water,smooth=True)
for _ in range(1100):
    x=random.uniform(-14,28); y=random.choice(RIV)+random.gauss(0,.12); o=inst(random.choice(rocks),(x,y,-.06),random.uniform(.04,.15)); o.scale.z*=.6
for _ in range(420): inst(random.choice(clumps),(random.uniform(-14,28),random.choice((RIV[0]-.2,RIV[1]+.2))+random.gauss(0,.08),-.04),random.uniform(1.2,2.4))
# village
bamboo=mat("bmb","#d4a84e","#9a7430",14,.55); thatch=mat("thatch","#6e4a22","#b98a3a",11); yellow=mat("ylw","#ffd21f","#e0a414",5); white=mat("wht","#fbf7ee"); dark=mat("dk","#24140e")
walls=[bamboo]+[pmat("wall%d"%i,[(.35,a),(.65,b)],7,(3,3,.25),bump=.8) for i,(a,b) in enumerate((("#1f6f6a","#3aa79a"),("#9c3b26","#d0603a"),("#2c5c8c","#4f8fc0"),("#b88a1e","#e8bc3c")))]
tiles=[pmat("tile%d"%i,[(.35,a),(.65,b)],9,bump=1) for i,(a,b) in enumerate((("#8a2c18","#cc5530"),("#5a2a20","#94503a")))]
def house(cx,cy,wall,roof,sc_=1.0,detail=True):
    old=set(col.objects); fz=.7
    for x in (-1.5,0,1.5):
        for y in (0,1.8): box((x,y,fz/2),(.16,.16,fz),wm[2])
    box((0,.9,fz),(3.6,2.2,.12),wm[1]); box((0,1.75,fz+1.05),(3.4,.1,2.0),wall); box((-1.68,1.0,fz+1.05),(.08,1.5,2.0),wall); box((1.68,1.0,fz+1.05),(.08,1.5,2.0),wall)
    for k in range(-12,13): plank((k*.135,1.66,fz+1.05),(.125,.05,2.0),wall)
    box((-.6,1.6,fz+.85),(.75,.06,1.6),dark)
    for dx in (-1.02,-.18): box((dx,1.57,fz+.85),(.09,.06,1.66),yellow)
    box((.9,1.6,fz+1.2),(.75,.05,.65),dark)
    for dx in (.52,.9,1.28): box((dx,1.55,fz+1.2),(.05,.05,.7),white)
    for dz in (-.34,.34): box((.9,1.55,fz+1.2+dz),(.82,.06,.06),white)
    for sg in (-1,1):
        for row in range(9):
            t=(row+.5)/9
            for k in range(14 if detail else 3):
                o=box((sg*t*2.3,-.35+(k*.17 if detail else k*.8+.3),fz+3.35-t*1.25+random.uniform(-.008,.008)),(.34,.165 if detail else .8,.06),roof); o.rotation_euler.y=sg*.5
    obj("gbl",[(-1.75,1.68,fz+2.0),(1.75,1.68,fz+2.0),(0,1.68,fz+3.1)],[(0,1,2)],wall)
    for i in range(3): box((-.6,-.3-i*.22,fz-.18-i*.22),(.8,.24,.07),wm[0])
    root=bpy.data.objects.new("house",None); col.objects.link(root)
    for o in set(col.objects)-old-{root}:
        if o.parent is None: o.parent=root
    root.location=(cx,cy,0); root.scale=(sc_,)*3
house(.9,3.2,walls[0],thatch)
for i,(x,y,w,r) in enumerate(((-7,2.8,1,0),(4.6,3.3,3,1),(-13,4,4,1),(-9,10.5,2,0),(-3,11,4,1),(3.5,10.2,1,1),(9.5,11.5,3,0),(16,10.5,2,1),(22,11,4,0),(-16,13,3,1),(0,16,2,0),(13,17,1,1))):
    house(x,y,walls[w],tiles[r] if i%3 else thatch,.9 if y>5 else .8,y<5)
# mosque
box((6.8,15,1.3),(3.6,3,2.6),white)
def ball(c,r,m,sq=(1,1,1),parent=None,sub=3):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r); me=bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new("b",me); col.objects.link(o); o.location=c; o.scale=sq; o.parent=parent; return o
dome=mat("dome","#127a58",rough=.25)
ball((6.8,15,2.7),1.25,dome,(1,1,1.05),sub=4); box((6.8,15,4.2),(.05,.05,.5),yellow); box((9.2,14.2,2.6),(.6,.6,5.2),white); ball((9.2,14.2,5.3),.45,dome); box((9.2,14.2,5.9),(.04,.04,.4),yellow)
for k in range(5): box((5.5+k*.65,13.47,.9),(.38,.06,1.5),dark)
# paddies, volcano, hills
rice=clump(gm[1],18,.2,.42,.07,.008); pw=mat("paddy","#4e7a52",rough=.08)
for px,py in ((-18,20),(-8,22),(2,23),(12,22),(22,19),(-13,31),(8,32),(23,31)):
    box((px,py,.02),(8.6,7.2,.04),pw); box((px,py-3.7,.08),(9,.22,.16),dirt)
    for i in range(20):
        for j in range(15): inst(rice,(px-4+i*.42,py-3.3+j*.46,.02),random.uniform(.7,1))
mt=pmat("volc",[(.35,"#3d5a5e"),(.55,"#57787a"),(.7,"#7d9a8e")],.08,bump=1,bdist=2)
def mountain(cx,cy,R,H):
    n,m=72,16; v=[];f=[]
    for j in range(m+1):
        t=j/m
        for i in range(n):
            a=6.283*i/n; r=R*(1-t)**1.35+R*.07
            k=1+noise.noise(Vector((math.cos(a)*5,math.sin(a)*5,t*4+cx)))*.16
            v.append((cx+math.cos(a)*r*k,cy+math.sin(a)*r*k,H*t*(1+.05*noise.noise(Vector((i*.4,cx,j))))))
    for j in range(m):
        for i in range(n): a=j*n+i; b=j*n+(i+1)%n; f.append((a,b,b+n,a+n))
    obj("mt",v,f,mt,smooth=True)
mountain(14,105,42,30); mountain(-52,112,34,19); mountain(70,100,32,17)
crowns=[leaves(lv[i%3]) for i in range(5)]
for x,y,s in ((-5,4.3,1.0),(3.0,9.3,1.1),(-11,8.6,1.3),(8.4,1.9,1.35),(18.5,3.4,1.2),(19,9.4,1.3),(-18,9,1.5),(27,13,1.7),(5,19,1.4),(-6,17,1.5),(18,15,1.6)): tree(x,y,s)
leafm=mat("banana","#2f8420","#8ccc38",3,.45)
def banana(x,y,s=1.0):
    z=height(x,y); limb((x,y,z),(x,y,z+1.6*s),.12*s,.07*s)
    for k in range(9):
        a=k*.72+random.random(); v=[];f=[]
        for i in range(13):
            t=i/12; L=1.45*s*t; w=.3*s*math.sin(math.pi*min(.97,t+.05)); px,py=math.cos(a)*L,math.sin(a)*L; h=1.6*s+1.1*s*t-1.3*s*t*t
            v+=[(x+px-math.sin(a)*w,y+py+math.cos(a)*w,z+h-.07),(x+px,y+py,z+h),(x+px+math.sin(a)*w,y+py-math.cos(a)*w,z+h-.07)]
        for i in range(12): q=i*3; f+=[(q,q+1,q+4,q+3),(q+1,q+2,q+5,q+4)]
        obj("bl",v,f,leafm,smooth=True)
for x,y,s in ((-3.2,4.4,1),(3.6,5.0,.9),(-9.5,4.6,1.1),(6.0,4.4,1.0),(9.8,3.4,.9),(19.5,5.0,1.1),(-6,9,1),(12,9,1.1),(1,9.2,.9)): banana(x,y,s)
def palm(x,y,h):
    limb((x,y,0),(x+.4,y,h),.19,.11); top=Vector((x+.4,y,h))
    for k in range(10):
        a=k*.63; prev=top
        for i in range(1,7):
            t=i/6; p=top+Vector((math.cos(a)*2.3*t,math.sin(a)*2.3*t,1.0*t-1.8*t*t)); limb(prev,p,.028,.02)
            d=Vector((-math.sin(a),math.cos(a),0))*.5*(1-t*.65); obj("pl",[prev+d,prev,p,p+d-Vector((0,0,.2))],[(0,1,2,3)],leafm); obj("pl",[prev-d,prev,p,p-d-Vector((0,0,.2))],[(0,1,2,3)],leafm); prev=p
    for k in range(5): ball((top.x+math.cos(k*1.3)*.22,top.y+math.sin(k*1.3)*.22,h-.22),.15,wm[1])
for x,y,h in ((-6.5,6.0,5.2),(3.2,8.6,6),(10.5,4.8,5.5),(20,4.2,6.2),(-12,15,7),(15,13,6.5),(24,7,6),(-20,6,6),(-1,27,7),(18,28,8)): palm(x,y,h)
def fence(x0,x1,y):
    n=int((x1-x0)/.5)
    for i in range(n+1): box((x0+i*.5,y,.35),(.07,.07,.75),bamboo,random.uniform(-.2,.2))
    for z in (.3,.6): box(((x0+x1)/2,y-.04,z),(x1-x0,.04,.055),bamboo)
fence(-6,-1.8,2.0); fence(3.2,6,1.9); fence(9,16,1.9)
# jemuran, pos ronda, warung, sumur
for x in (-4.6,-2.6): box((x,3.3,.8),(.07,.07,1.6),wm[2])
box((-3.6,3.3,1.55),(2.0,.02,.02),dark)
for i,c in enumerate(("#d8322a","#2f6fd0","#ffd21f","#2f9a5a")):
    box((-4.25+i*.43,3.3,1.2),(.34,.03,.62),pmat("cl%d"%i,[(.4,c),(.6,c)],30,bump=.6,haze=False))
for x in (2.9,3.9):
    for y in (2.2,2.9): box((x,y,.8),(.1,.1,1.6),wm[1])
box((3.4,2.55,.55),(1.2,.9,.1),bamboo); box((3.4,2.55,1.65),(1.5,1.2,.1),thatch); limb((4.0,2.2,1.55),(4.0,2.2,1.0),.11,.11)
for i in range(28):
    a=6.283*i/28; box((13.6+math.cos(a)*.45,2.6+math.sin(a)*.45,.28),(.11,.18,.56),rocks and stone,a)
# jackfruit tree + fruits
nk=mat("nangka","#7f9a24","#d8c43a",9)
def jackfruit(c,s=1.0):
    root=bpy.data.objects.new("j",None); col.objects.link(root); root.location=c
    ball((0,0,0),.36*s,nk,(1,.92,1.3),root,4)
    for i in range(300):
        z=1-2*(i+.5)/300; a=i*2.39996; rr=math.sqrt(1-z*z); ball((math.cos(a)*rr*.36*s,math.sin(a)*rr*.33*s,z*.468*s),.027*s,nk,parent=root,sub=1)
    box((0,0,.5*s),(.07*s,.07*s,.14*s),wm[1]).parent=root
    return root
jackfruit((8.0,1.62,1.55),.6); jackfruit((8.55,1.7,2.0),.5); jackfruit((8.3,1.6,.95),.45)
# bale
bx,by=-.55,.95
for x in (-.85,.85):
    for y in (-.3,.3): box((bx+x,by+y,.22),(.1,.1,.45),wm[2])
for k in range(9): plank((bx,by-.34+k*.085,.47),(1.95,.075,.06),bamboo)
pillow=ball((bx-.68,by,.57),.14,white,(1,1.5,.7))
# ================= 3D RIGGED CHARACTERS =================
S=.275
def cloth(n,base,line,s=11.0):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links.new; b=N["Principled BSDF"]; b.inputs["Roughness"].default_value=.8
    tc=N.new("ShaderNodeTexCoord"); sp=N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp.inputs[0])
    def stripe(o):
        mu=N.new("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.inputs[1].default_value=s; L(sp.outputs[o],mu.inputs[0])
        fr=N.new("ShaderNodeMath"); fr.operation="FRACT"; L(mu.outputs[0],fr.inputs[0])
        lt=N.new("ShaderNodeMath"); lt.operation="LESS_THAN"; lt.inputs[1].default_value=.14; L(fr.outputs[0],lt.inputs[0]); return lt.outputs[0]
    ad=N.new("ShaderNodeMath"); ad.operation="MAXIMUM"; L(stripe("X"),ad.inputs[0]); L(stripe("Z"),ad.inputs[1])
    mx=N.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.inputs[6].default_value=lin(base); mx.inputs[7].default_value=lin(line); L(ad.outputs[0],mx.inputs[0]); L(mx.outputs[2],b.inputs["Base Color"])
    no=N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=90; L(tc.outputs["Object"],no.inputs["Vector"]); bp=N.new("ShaderNodeBump"); bp.inputs["Distance"].default_value=.006; L(no.outputs["Fac"],bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"])
    return m
def lathe(p,prof,m,sq=(1,1),n=32):
    v=[];f=[]
    for z,r in prof:
        for i in range(n): a=6.283*i/n; v.append((math.cos(a)*r*sq[0],math.sin(a)*r*sq[1],z))
    for j in range(len(prof)-1):
        for i in range(n): a=j*n+i; b=j*n+(i+1)%n; f.append((a,b,b+n,a+n))
    f.append(tuple(range(n))[::-1]); f.append(tuple((len(prof)-1)*n+i for i in range(n)))
    o=obj("lt",v,f,m); o.parent=p
    for q in o.data.polygons: q.use_smooth=len(q.vertices)==4
    return o
def emp(p=None,loc=(0,0,0)):
    o=bpy.data.objects.new("e",None); col.objects.link(o); o.parent=p; o.location=loc; return o
def bone(p,r0,r1,m):   # unit-length tapered segment along +Z, stretched between joints
    o=lathe(p,[(0,r0*.7),(.06,r0),(.94,r1),(1,r1*.7)],m,n=14); return o
def span(o,a,b):
    d=b-a; o.location=a; o.rotation_mode="QUATERNION"; o.rotation_quaternion=d.to_track_quat("Z","Y"); o.scale=(1,1,max(.01,d.length))
def ik(a,t,l1,l2,pole):
    d=t-a; L=max(.05,min(d.length,l1+l2-.001)); d.normalize(); t=a+d*L
    x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(0,l1*l1-x*x)); p=pole-d*pole.dot(d); p.normalize(); return a+d*x+p*h,t
skin=mat("skin","#f0bd92","#e6ab80",14,.55); blk=mat("eye","#120c0a",rough=.08); ew=mat("eyew","#ffffff",rough=.15); lip=mat("lip","#8a2430",rough=.4); inside=mat("inside","#2a0a0e"); hair=mat("hair","#17110f",rough=.45); peci=mat("peci","#141218","#23202a",60,.6)
limbk=bpy.data.materials.new("stick"); limbk.use_nodes=True; _b=limbk.node_tree.nodes["Principled BSDF"]; _b.inputs["Base Color"].default_value=(.004,.003,.004,1); _b.inputs["Roughness"].default_value=.55; _b.inputs["Specular IOR Level"].default_value=.15
def noodle(p,r):   # one black tube that bends smoothly through the joint
    cu=bpy.data.curves.new("n","CURVE"); cu.dimensions="3D"; cu.bevel_depth=r; cu.bevel_resolution=4; cu.use_fill_caps=True; cu.materials.append(limbk)
    sp=cu.splines.new("POLY"); sp.points.add(12)
    o=bpy.data.objects.new("n",cu); col.objects.link(o); o.parent=p; return o
def bend(o,a,j,b):
    c=j*2-(a+b)/2; c=j.lerp(c,.6)
    for i,pt in enumerate(o.data.splines[0].points):
        t=i/12; q=a*(1-t)**2+c*2*t*(1-t)+b*t*t; pt.co=(q.x,q.y,q.z,1)
class Char:
    def __init__(s,shirt,sar,woman=False,head="peci",ph=0):
        s.keys={}; s.talk={}; s.ph=ph
        s.root=emp(); s.pelvis=emp(s.root,(0,0,.62)); s.torso=emp(s.pelvis)
        lathe(s.torso,[(-.02,.165),(.1,.16),(.27,.185),(.4,.19),(.47,.13),(.5,.06)],shirt,(1.05,.72))
        for k in range(4): ball((0,-.138,.08+k*.095),.014,ew,parent=s.torso,sub=2)
        for x in (-.07,.07): box((x,-.125,.43),(.09,.03,.035),shirt).parent=s.torso
        lathe(s.pelvis,[(-.34,.165),(-.24,.158),(-.12,.17),(0,.175),(.05,.168)],sar,(1.12,.98))
        lathe(s.pelvis,[(.02,.178),(.075,.176)],hair if woman else wm[2],(1.13,1.0))
        s.neck=emp(s.torso,(0,0,.48)); lathe(s.neck,[(0,.062),(.1,.058)],skin)
        h=s.head=emp(s.neck,(0,0,.08)); ball((0,0,.2),.235,skin,(1,.93,1.05),h,4)
        for sg in (-1,1): ball((sg*.232,.0,.18),.052,skin,(.55,.8,1),h,2); ball((sg*.135,-.19,.13),.045,mat("blush","#ee8a78"),(1,.3,.65),h,2)
        ball((0,-.225,.165),.042,skin,(1,.9,.85),h,3)
        s.eyes=[];s.brows=[]
        for sg in (-1,1):
            e=emp(h,(sg*.085,-.19,.235)); ball((0,0,0),.055,ew,(1,.6,1.1),e); ball((0,-.03,-.002),.028,blk,(1,.55,1.1),e); ball((-.008,-.047,.012),.007,ew,parent=e,sub=2); s.eyes.append(e)
            lid=box((sg*.085,-.215,.305),(.12,.035,.024),skin); lid.parent=h
            b=box((sg*.09,-.212,.335),(.105,.028,.026),hair); b.parent=h; s.brows.append(b)
        s.mouth=ball((0,-.212,.085),.05,inside,(1,.35,.5),h); s.teeth=box((0,-.232,.1),(.07,.014,.022),ew); s.teeth.parent=h
        s.beads=[ball((0,-.22,.09),.012,lip,parent=h,sub=2) for _ in range(13)]
        if head=="peci":
            lathe(h,[(.33,.205),(.4,.202),(.47,.178),(.485,.11)],peci,(1,.93)); 
            for sg in (-1,1): ball((sg*.2,.02,.26),.07,hair,(.5,1,1),h,2)
            ball((0,.08,.27),.2,hair,(1.02,.8,.9),h)
        elif head=="sanggul":
            ball((0,.035,.28),.245,hair,(1.02,.95,.88),h,4); ball((0,.24,.27),.12,hair,parent=h); ball((.13,.22,.36),.035,yellow,parent=h,sub=2)
            for sg in (-1,1): ball((sg*.245,-.01,.11),.022,yellow,parent=h,sub=2)
        else:
            lathe(h,[(.33,.3),(.35,.29),(.39,.17),(.52,.02)],thatch)
        s.sweat=[ball((sg*.25,-.14,.32),.026,mat("swt","#7fd4ff",rough=.05),(1,1,1.5),h,2) for sg in (-1,1)]
        s.arm=[(noodle(s.torso,.022),ball((0,0,0),.042,limbk,(1,.8,1),s.torso,3)) for _ in (0,1)]
        s.leg=[(noodle(s.root,.026),ball((0,0,0),.062,limbk,(1,1.7,.6),s.root,3)) for _ in (0,1)]
    def key(s,f,**kw):
        for k,v in kw.items(): s.keys.setdefault(k,{})[f]=v
    def solve(s,frames):
        fr=np.array(frames); s.val={k:np.interp(fr,sorted(d),[d[i] for i in sorted(d)]) for k,d in s.keys.items()}
    def get(s,k,f,d=0.0): return float(s.val[k][f]) if k in s.val else d
    def pose(s,f,pos,yaw,walk,phase,lie=0.0):
        t=f/24; G=lambda k,d=0.0:s.get(k,f,d)
        hop=G("hop")*S; drop=min(0,hop); up=max(0,hop); br=math.sin(t*2.6+s.ph)*.008
        s.root.location=(pos[0],pos[1],pos[2]+up); s.root.rotation_euler=(0,lie,yaw)
        s.pelvis.location=(math.sin(phase)*.025*walk,0,.62+drop*.95+abs(math.cos(phase))*.03*walk+br)
        lean=G("lean")*.016; s.torso.rotation_euler=(.06*walk-drop*.5,lean,math.sin(phase)*.12*walk)
        s.head.rotation_euler=(math.sin(t*1.7+s.ph)*.04,G("tilt")*.022,math.sin(t*1.1+s.ph*2)*.07)
        inv=s.torso.matrix_basis
        for i,sg in enumerate((-1,1)):
            side="L" if sg<0 else "R"; ax=G("a%sx"%side,sg*1.1); ay=G("a%sy"%side,3.0); front=G("f"+side)
            sh=Vector((sg*.2,0,.4)); rest=ay<3.3
            tgt=Vector((ax*S,-.1-.14*front-(.05 if not rest else 0),ay*S-.62+(-drop*0)))
            if walk>.3 and rest: tgt=Vector((sg*.29,-.02-sg*math.sin(phase)*.2,.06+abs(math.sin(phase))*.04))
            el,hd=ik(sh,tgt,.27,.27,Vector((sg,.5,-.6)))
            tube,hand=s.arm[i]; bend(tube,sh,el,hd); hand.location=hd
        for i,sg in enumerate((-1,1)):
            sw=math.sin(phase)*sg
            foot=Vector((sg*.11,-sw*.22*walk,.045+max(0,math.cos(phase)*sg)*.12*walk))
            if drop<-.2: foot=Vector((sg*.2,-.16+drop*.3,.045))
            hip=Vector((sg*.09,0,s.pelvis.location.z-.04)); kn,ft=ik(hip,foot,.27,.27,Vector((sg*.15,-1,0)))
            tube,foot_=s.leg[i]; bend(tube,hip,kn,ft); foot_.location=ft+Vector((0,-.05,-.012))
        # face
        eo=max(0,min(1.3,G("eo",1))); blink=((t+s.ph*1.7)%3.4)<.11
        if blink: eo=min(eo,.08)
        for e in s.eyes: e.scale=(1,1,max(.07,eo)); e.location.z=.235
        ang=G("brow"); lift=G("brow_lift")
        for i,sg in enumerate((-1,1)):
            b=s.brows[i]; b.rotation_euler.y=sg*ang*1.4; b.location.z=.325+.035*lift-(.02 if ang>.1 else 0)
        tk=s.talk.get(f,0.0); op=max(G("mo_open"),tk); sm=G("mo_smile",.4)
        if tk>.12 and sm>-.2: sm=max(sm,.35)
        w=.075 if sm>0 else .06; zc=.085
        s.mouth.scale=(w/.05*.9,.35,max(.02,op*.9)); s.mouth.location.z=zc-.022*op; s.mouth.hide_render=op<.08
        s.teeth.hide_render=op<.25; s.teeth.location.z=zc-.022*op+.035*op
        for k,b in enumerate(s.beads):
            u=k/12*2-1; z=zc+sm*.038*(u*u-.45)
            if op>.08: z=(zc-.022*op)+(1 if k%2 else -1)*math.sqrt(max(0,1-u*u))*.042*op+sm*.02*(u*u-.5)
            b.location=(u*w,-.218+abs(u)*.014,z)
        for o in s.sweat: o.hide_render=G("sweat")<.5; o.location.z=.32-((t*1.6)%1)*.08
kab=Char(cloth("baju","#f4efe0","#d8d0bc",22),cloth("sarungk","#0f6a46","#f0d870",9),False,"peci",0)
ibu=Char(cloth("kebaya","#c92a68","#ff86b0",16),cloth("sarungi","#6a2f12","#f2b640",8),True,"sanggul",1.3)
warga=[Char(cloth("w%d"%i,a,b,14),cloth("ws%d"%i,c,d,8),False,"caping",i*2.1) for i,(a,b,c,d) in enumerate((("#2f6fd0","#8fc0ff","#3a2a5a","#c0a0e0"),("#e87a1c","#ffc070","#20506a","#8ad0e0")))]
# ================= PHOTO TEXTURES + HDR =================
def IMG(n,data=False):
    i=bpy.data.images.load(os.path.join(HERE,"tex",n),check_existing=not data)
    if data: i.colorspace_settings.name="Non-Color"
    return i
def photo(n,img,bump,scale,tint="#ffffff",rough=.75,strength=.8,gain=1.0):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links.new; b=N["Principled BSDF"]; b.inputs["Roughness"].default_value=rough
    ge=N.new("ShaderNodeNewGeometry"); mp=N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(scale,)*3; L(ge.outputs["Position"],mp.inputs["Vector"])
    def t(name,data):
        x=N.new("ShaderNodeTexImage"); x.image=IMG(name,data); x.projection="BOX"; x.projection_blend=.25; L(mp.outputs[0],x.inputs["Vector"]); return x.outputs["Color"]
    mx=N.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.blend_type="MULTIPLY"; mx.inputs[0].default_value=1; L(t(img,False),mx.inputs[6]); mx.inputs[7].default_value=lin(tint); vm=N.new("ShaderNodeVectorMath"); vm.operation="SCALE"; vm.inputs["Scale"].default_value=gain; L(mx.outputs[2],vm.inputs[0]); L(vm.outputs[0],b.inputs["Base Color"])
    bp=N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=strength; bp.inputs["Distance"].default_value=.02; L(t(bump,True),bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"])
    return m
W=lambda n,c: photo(n,"wood_color.jpg","wood_color.jpg",.85,c,.6,gain=3.4)
B=lambda n,c,s=.9: photo(n,"brick_color.jpg","brick_color.jpg",s,c,.85,1)
RF=lambda n,c: photo(n,"roof_color.jpg","roof_color.jpg",.9,c,.6,1)
swap={bamboo:W("tbmb","#ffe08a"),walls[0]:W("tw0","#ffd9a0"),walls[1]:W("tw1","#5fe0d0"),walls[2]:W("tw2","#ff8a60"),walls[3]:W("tw3","#80c0ff"),walls[4]:W("tw4","#ffd040"),
 wm[0]:W("tm0","#d0a080"),wm[1]:W("tm1","#e8c0a0"),wm[2]:W("tm2","#a08070"),tiles[0]:RF("tt0","#ffc0a0"),tiles[1]:RF("tt1","#c0a090"),thatch:photo("tth","thatch_color.jpg","thatch_color.jpg",.9,"#ffe0b0",.8,1),stone:B("tst","#b8b0a8",1.4),white:B("twh","#fff8ee",.7)}
for o in col.objects:
    if o.type=="MESH":
        for i,m in enumerate(o.data.materials):
            if m in swap and o not in (pillow,): o.data.materials[i]=swap[m]
# ground: photo grass in the meadow
ge=N_.new("ShaderNodeNewGeometry"); mp=N_.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(.55,.55,.55); nt.links.new(ge.outputs["Position"],mp.inputs["Vector"])
gt=N_.new("ShaderNodeTexImage"); gt.image=IMG("grass_color.jpg"); nt.links.new(mp.outputs[0],gt.inputs["Vector"])
tm=N_.new("ShaderNodeMix"); tm.data_type="RGBA"; tm.blend_type="MULTIPLY"; tm.inputs[0].default_value=1; tm.inputs[7].default_value=lin("#d8f0a0"); nt.links.new(gt.outputs["Color"],tm.inputs[6]); nt.links.new(tm.outputs[2],mx.inputs[7])
# road: CC0 soil
gs=N_.new("ShaderNodeTexImage"); gs.image=IMG("soil_color.jpg"); nt.links.new(mp.outputs[0],gs.inputs["Vector"])
sm_=N_.new("ShaderNodeMix"); sm_.data_type="RGBA"; sm_.blend_type="MULTIPLY"; sm_.inputs[0].default_value=1; sm_.inputs[7].default_value=lin("#ffc890"); nt.links.new(gs.outputs["Color"],sm_.inputs[6]); nt.links.new(sm_.outputs[2],mx.inputs[6])
# river ripples: procedural
wn_=water.node_tree; wN=wn_.nodes; wb=wN["Principled BSDF"]; wg=wN.new("ShaderNodeNewGeometry"); wmp=wN.new("ShaderNodeMapping"); wmp.inputs["Scale"].default_value=(1,1.8,1); wn_.links.new(wg.outputs["Position"],wmp.inputs["Vector"])
wt=wN.new("ShaderNodeTexNoise"); wt.inputs["Scale"].default_value=2.2; wt.inputs["Detail"].default_value=3; wn_.links.new(wmp.outputs[0],wt.inputs["Vector"])
bp=wN.new("ShaderNodeBump"); bp.inputs["Distance"].default_value=.08; wn_.links.new(wt.outputs["Fac"],bp.inputs["Height"]); wn_.links.new(bp.outputs[0],wb.inputs["Normal"])
# sky: HDR photo lights the scene, a clean gradient is what the camera sees
wd=bpy.data.worlds.new("w"); sc.world=wd; wd.use_nodes=True; nt_=wd.node_tree; N=nt_.nodes; L=nt_.links.new
env=N.new("ShaderNodeTexEnvironment"); env.image=IMG("spruit_sunrise_1k.hdr")
tc=N.new("ShaderNodeTexCoord"); sp=N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"],sp.inputs[0])
rp=N.new("ShaderNodeValToRGB"); e=rp.color_ramp.elements; e[0].color=lin("#ffd9a8"); e[1].position=.5; e[1].color=lin("#1766c0"); x_=e.new(.14); x_.color=lin("#8fd0f4"); L(sp.outputs["Z"],rp.inputs[0])
a_=N["Background"]; L(env.outputs[0],a_.inputs["Color"]); a_.inputs["Strength"].default_value=.55
b_=N.new("ShaderNodeBackground"); L(rp.outputs[0],b_.inputs["Color"]); lp=N.new("ShaderNodeLightPath"); ms=N.new("ShaderNodeMixShader"); L(lp.outputs["Is Camera Ray"],ms.inputs[0]); L(a_.outputs[0],ms.inputs[1]); L(b_.outputs[0],ms.inputs[2]); L(ms.outputs[0],N["World Output"].inputs["Surface"])
def sun(d,en,c,ang):
    l=bpy.data.lights.new("s","SUN"); l.energy=en; l.color=lin(c)[:3]; l.angle=math.radians(ang); o=bpy.data.objects.new("s",l); col.objects.link(o); o.rotation_euler=Vector(d).to_track_quat("Z","Y").to_euler()
sun((-.62,-.5,.55),4.6,"#ffdcae",1.5); sun((.7,.55,.4),2.2,"#ffc27a",3)
clm=mat("cloud","#fff6ea"); CL=[]
for k in range(9):
    r_=emp(loc=(-70+k*18,130,random.uniform(32,52))); CL.append(r_)
    for j in range(14): o=ball((random.gauss(0,4),random.gauss(0,1),random.random()*1.8),random.uniform(1.4,3),clm,(1,1,.65),r_,2); o.visible_shadow=False
# ---------- props ----------
empty=lambda loc: emp(loc=loc); mesh_ball=ball
k_=open(os.path.join(HERE,"kabayan.py")).read()
def kc(a,b): i=k_.index(a); return k_[i:k_.index(b,i)]
exec(kc("snail=empty","splash="))
splash=[ball((0,0,-9),.04,white,sub=1) for _ in range(24)]; DUST=[ball((0,0,-9),.06,mat("dust","#d9a878"),sub=2) for _ in range(14)]
CHICK=[]
for x,y in ((1.5,-.3),(2.2,1.0),(-2.2,1.4),(5.2,1.2),(12.9,2.9),(-4,0)):
    r=emp(loc=(x,y,height(x,y))); body=mat("chk","#f4ecd8","#d99a5a",9); ball((0,0,.2),.13,body,(1.3,1,1),r); ball((.17,0,.33),.07,body,parent=r); ball((.25,0,.32),.028,yellow,parent=r); ball((.17,0,.41),.03,mat("red2","#d8322a"),parent=r)
    for s_ in (-.05,.05): box((0,s_,.04),(.02,.02,.12),yellow).parent=r
    CHICK.append(r)
BUTT=[]
for k in range(5):
    r_=emp(); m_=mat("bt%d"%k,("#f2a93a","#e86aa0","#f4e05a","#70c0ff","#ffffff")[k])
    for s_ in (-1,1): ball((.045*s_,0,0),.05,m_,(1,.15,.75),r_,2)
    BUTT.append(r_)
fruit=jackfruit((7.6,.6,.36),.82)
# ---------- timeline (same choreography keys as the 2D version) ----------
FPS=24; CUT=[0,5.1,9.8,13.0,16.3,21.3,26.2,31.1,33.3,36.6,39.2,44.0,49.1,50.6]; N=int(CUT[-1]*FPS)
def shot(f):
    t=f/24; i=max(k for k in range(13) if t>=CUT[k]); return i,min(1,(t-CUT[i])/(CUT[i+1]-CUT[i])),t-CUT[i]
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
exec(kc("down=dict(","for t_,n_,root in"))
wv=wave.open(os.path.join(HERE,"audio/kabayan.wav")); sr=wv.getframerate(); au=np.frombuffer(wv.readframes(wv.getnframes()),np.int16).astype(float)
rms=np.array([np.sqrt(np.mean(au[int(i*sr/FPS):int((i+1)*sr/FPS)]**2)+1) if int(i*sr/FPS)<len(au) else 0 for i in range(N)])
op=np.clip((rms-np.percentile(rms,95)*.08)/(np.percentile(rms,95)*.92),0,1)
TALK={"kab":[(19.9,21.0),(26.4,30.7),(40.3,43.9),(48.35,48.9)],"ibu":[(6.9,9.6),(37.8,38.9)]}
for c,n in ((kab,"kab"),(ibu,"ibu")):
    for f in range(N):
        if any(a<=f/FPS<=b for a,b in TALK[n]): c.talk[f]=float(op[f])
for i,w in enumerate(warga): w.key(0,aLx=-1.1,aRx=1.1,aLy=3,aRy=3,eo=1,mo_smile=.7)
frames=list(range(N))
for c in [kab,ibu]+warga: c.solve(frames)
t_all=np.arange(N)/FPS
def track(keys): k=np.array(keys,float); return np.stack([np.interp(t_all,k[:,0],k[:,i]) for i in range(1,k.shape[1])],1)
KP=track([(0,.2,.95),(6.9,.2,.95),(7.5,-.3,.35),(9.8,-.3,.35),(13,3.0,.4),(16.2,3.9,.4),(17.3,7.0,.7),(21.5,7.0,.7),(23.7,12,4.7),(34.55,12,4.7),(34.6,1.7,.3),(35.55,.2,.6),(35.9,.2,.95),(36.6,.2,.95),(37.2,-.5,.35),(50.6,-.5,.35)])
IP=track([(0,.4,2.3),(5.2,.4,2.3),(6.7,.75,.75),(9.8,.75,.75),(36.55,1.9,.6),(36.6,1.9,.6),(38,.6,.35),(50.6,.6,.35)])
# lie: 1 = lying on the bale, 0 = standing
LIE=np.interp(t_all,[0,6.9,7.45,35.55,36.0,36.6,37.15,50.6],[1,1,0,0,1,1,0,0])
def smoothv(a,s=4):
    k=np.exp(-.5*(np.arange(-3*s,3*s+1)/s)**2); k/=k.sum(); p=np.pad(a,(3*s,3*s),mode="edge"); return np.convolve(p,k,"valid")
def motion(P,base_yaw):
    d=np.diff(P,axis=0,prepend=P[:1]); sp=np.hypot(d[:,0],d[:,1]); sp[sp>.6]=0
    phase=np.cumsum(sp)*6.2; walk=smoothv(np.clip(sp/.025,0,1),3)
    head=np.clip(np.arctan2(d[:,0],-d[:,1]+1e-9),-1.35,1.35); yaw=np.where(sp>.006,head,base_yaw)
    return walk,phase,smoothv(yaw,4)
kyaw=np.interp(t_all,[0,7.5,9.8,16,17.4,23.6,26,31,36.6,37.3,50.6],[0,.3,.3,0,.15,0,.55,.55,0,.35,.35])
kw_,kph,kyw=motion(KP,kyaw); iw_,iph,iyw=motion(IP,np.full(N,-.4))
def fruit_pos(t,f):
    k=KP[f]; rot=(0,0,0); sc3=(1,1,1)
    if t<16.3: p=(7.6,.6,.36)
    elif t<21.3:
        s=t-16.3; p=(k[0]+.6-.65*ease(s/1.2)+(.022*math.sin(t*40) if 1.5<s<3.75 else 0),k[1]-.38,fruit_z(s))
        q=s-3.95; sq=.22*max(0,1-q/.3) if q>=0 else 0; sc3=(1+sq,1+sq,1-sq)
    elif t<23.7: p=(k[0]+.75,k[1]-.15,.38); rot=(0,(k[0]-7)*2.4,0)
    elif t<31.1: p=(12.75,4.9,.38+.015*math.sin(t*3))
    elif t<31.8: u=(t-31.1)/.7; p=(12.75+.3*u,4.9+1.9*u,.38*(1-u)+.7*math.sin(math.pi*u))
    elif t<36: p=(13.05+(t-31.8)*1.0,6.8,.03+.04*math.sin(t*5)); rot=(.15*math.sin(t*3),t*.9,0)
    else: p=(-2.6+max(0,t-47.7)*1.9,6.7,.03+.05*math.sin(t*6)); rot=(0,t*1.3,0)
    return Vector(p),rot,sc3
# camera: follows the subject in one unbroken move
FO=[];CO=[]
for f in range(N):
    t=f/FPS; kp=Vector((KP[f,0],KP[f,1],0)); ip=Vector((IP[f,0],IP[f,1],0)); fp=fruit_pos(t,f)[0]; fp=Vector((fp.x,fp.y,0))
    F_=kp.copy()
    F_=F_.lerp((kp+ip)/2,ease((t-5.1)/1.2)*(1-ease((t-9.8)/1.2))+ease((t-36.6)/1.4)*(1-ease((t-49.1)/1.0)))
    F_=F_.lerp((kp+fp)/2,ease((t-21.3)/1)*(1-ease((t-30.8)/.8)))
    if 30.8<t<36.6:
        u=ease((t-30.8)/1.0); F_=kp.lerp(fp,u) if t<33.4 else Vector((13.05+1.6*1.0,6.8,0)).lerp(Vector((.2,.9,0)),ease((t-33.4)/2.6))
    F_=F_.lerp(Vector((-.2,3.0,0)),ease((t-48.9)/1.5))
    FO.append(F_)
CK=track([(0,-1.3,-3.6,1.5,.8),(4.8,.3,-4.0,1.7,.9),(7.5,.2,-4.8,1.7,1.0),(9.8,-.2,-4.6,1.6,1.0),(11.5,1.5,-4.0,1.5,.95),(14.5,.9,-2.9,.75,.6),(16.6,-1.4,-3.8,1.5,1.0),(18.5,.4,-4.1,1.4,.9),(21.3,.6,-3.8,1.5,.9),(23,-1.8,-4.8,2.3,.9),(26.5,-.9,-4.0,1.8,.9),(29.5,.9,-3.8,1.7,.9),(31.6,-.6,-4.6,2.4,.4),(33.4,-1,-5,3,.3),(34.7,0,-9,6,.6),(36.6,.9,-4.2,1.8,.9),(39.5,-.5,-4.0,1.6,1.1),(43.5,.5,-3.5,1.6,1.15),(47.7,.2,-3.8,1.7,1.2),(49.1,.3,-5.4,2.6,1.1),(50.6,.8,-9,5,.6)])
FX=np.stack([smoothv(np.array([v[i] for v in FO]),7) for i in range(3)],1)
CK=np.stack([smoothv(CK[:,i],6) for i in range(4)],1)
cam=bpy.data.cameras.new("c"); cam.lens=36; cam.sensor_fit="VERTICAL"; cam.sensor_height=36; cam.dof.use_dof=True; cam.dof.aperture_fstop=2.2
co=bpy.data.objects.new("c",cam); col.objects.link(co); sc.camera=co
def hide(o,h):
    o.hide_render=h
    for c in o.children: hide(c,h)
def scene_at(f):
    i,u,sec=shot(f); t=f/FPS
    fo=Vector(FX[f]); ox_,oy_,oz_,tz=CK[f]; pos=fo+Vector((ox_,oy_*1.1,oz_)); aim=fo+Vector((0,0,tz))
    shake=(.07*math.sin(t*55)*max(0,1-(t-47.85)*3) if 47.83<=t else 0)+(.05*math.sin(t*60)*max(0,(20.65-t)/.4) if 20.25<t<20.65 else 0)
    pos+=Vector((.015*math.sin(t*1.6)+shake,0,.012*math.sin(t*2.2)))
    co.location=pos; co.rotation_euler=(aim-pos).to_track_quat("-Z","Y").to_euler(); cam.dof.focus_distance=(aim-pos).length
    face=co.rotation_euler
    k=KP[f]; L_=ease(LIE[f]); kz=.66*L_
    kx=k[0]+(.62*L_ if L_>0 else 0)
    kab.pose(f,(kx,k[1],kz),kyw[f]*(1-L_),kw_[f],kph[f],-math.pi/2*L_)
    iv=5.1<=t<9.8 or t>=36.6
    ibu.pose(f,(IP[f,0],IP[f,1],0) if iv else (-300,0,0),iyw[f],iw_[f],iph[f])
    for n,w in enumerate(warga):
        x=(-7+t*.33) if n==0 else (19-t*.22); y=9.6 if n==0 else 9.2
        w.pose(f,(x,y,0),1.35 if n==0 else -1.35,1.0,t*5.5+n)
    fp,rot,sc3=fruit_pos(t,f); fruit.location=fp; fruit.rotation_euler=rot; fruit.scale=sc3
    snail.location=Vector((2.6+(t-13)*.62,.0,.03)) if 13<=t<16.3 else Vector((0,0,-9)); hide(snail,not 13<=t<16.3)
    on=23.55<=t<26.2; bulb.location=(k[0]+.05,k[1],2.15+.05*math.sin(t*5)); s_=ease((t-23.55)/.25) if on else 0; bulb.scale=(s_,)*3; hide(bulb,not on)
    for n,o in enumerate(zz):
        show=t<6.9 or 35.9<=t<36.6; p=(t*.55+n/3)%1
        o.location=(k[0]-.2+.3*p,k[1]-.15,1.05+.85*p); o.rotation_euler=face; o.scale=(1-p*.3,)*3; o.hide_render=not show
    bang.location=(k[0]-.3,k[1],2.1+.06*math.sin(t*25)); bang.rotation_euler=face; bang.hide_render=not(7.0<t<8.7)
    ask.location=(IP[f,0]+.25,IP[f,1],2.1+.05*math.sin(t*8)); ask.rotation_euler=face; ask.hide_render=not(37.9<t<39.2)
    hit=47.83<=t<49.1; plak.location=(IP[f,0]-.3,IP[f,1]-.3,2.15); s_=1+.5*max(0,1-(t-47.85)*5) if hit else 0; plak.scale=(s_,)*3; plak.rotation_euler=face; plak.hide_render=not hit
    for n,o in enumerate(splash):
        q=t-31.75; a=n*2.4; live=0<q<.8
        o.location=Vector((13.05+math.cos(a)*q*(.4+n%4*.15),6.8+math.sin(a)*q*.4,.05+q*(1.6+n%3*.5)-3.2*q*q)) if live else Vector((0,0,-9)); o.hide_render=not live
    for n,d in enumerate(DUST):
        q=t-20.25; a=n*.9; live=0<=q<.75
        d.location=Vector((k[0]+math.cos(a)*(.3+q*1.1),k[1]-.3+math.sin(a)*.3,.06+q*(.5+.1*(n%3)))) if live else Vector((0,0,-9)); d.hide_render=not live
    for n,c in enumerate(CHICK): c.rotation_euler=(0,.45*max(0,math.sin(t*3.3+n*2)),math.sin(t*.7+n)*1.4)
    for n,b in enumerate(BUTT):
        b.location=fo+Vector((math.sin(t*(.7+n*.2)+n*2)*1.8,1.0+math.cos(t*.5+n),1.3+.4*math.sin(t*1.9+n)+n*.15)); b.rotation_euler.z=t+n
        for s_,w in zip((-1,1),b.children): w.rotation_euler.y=s_*abs(math.sin(t*18+n))
    for n,c in enumerate(CL): c.location.x=-70+n*18+t*.3
    wmp.inputs["Location"].default_value=(-t*.18,t*.05,0)
sc.render.engine="CYCLES"; c=sc.cycles; c.samples=spp; c.use_denoising=True; c.use_adaptive_sampling=False; c.seed=0; sc.render.use_persistent_data=True
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=pct
sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.12
os.makedirs(OUT,exist_ok=True)
if SEL.startswith("f:"): todo=[int(x) for x in SEL[2:].split(",")]
else: i_,n_=map(int,SEL.split("/")); todo=list(range(0,N,2))[i_::n_]
for f in todo:
    scene_at(f); sc.render.filepath=os.path.join(OUT,"f%05d.png"%(f//2)); bpy.ops.render.render(write_still=True); print("frame",f,flush=True)
