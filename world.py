import bpy, sys, os, math, random
from mathutils import Vector, noise
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),"kit/rick-match/stories/01-salted-cows"); sys.path[:0]=[S+"/rig",S,S+"/../../kit2"]
import toonrig as TR
pct=int(sys.argv[1]); spp=int(sys.argv[2]); random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=sc.collection
def lin(h): return TR.hexlin(h)
def mat(n,c,c2=None,scale=3.0,rough=0.9):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value=rough; b.inputs["Specular IOR Level"].default_value=0.1
    b.inputs["Base Color"].default_value=lin(c)
    if c2:
        g=nt.nodes.new("ShaderNodeNewGeometry"); no=nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=scale; no.inputs["Detail"].default_value=6
        r=nt.nodes.new("ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=0.42; e[0].color=lin(c); e[1].position=0.6; e[1].color=lin(c2)
        nt.links.new(g.outputs["Position"],no.inputs["Vector"]); nt.links.new(no.outputs["Fac"],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs["Base Color"])
    return m
ink=TR.ink_mat(); ink.use_backface_culling=True
def obj(name,verts,faces,m,outline=0.0,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.materials.append(m)
    for p in me.polygons: p.use_smooth=smooth
    o=bpy.data.objects.new(name,me); col.objects.link(o); return o
def box(c,s,m,rz=0.0,bev=0.015):
    x,y,z=[v/2 for v in s]
    v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    o=obj("b",v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    o.location=c; o.rotation_euler.z=rz; md=o.modifiers.new("bv","BEVEL"); md.width=bev; return o
def height(x,y):
    d=max(0,y-12)
    return noise.noise(Vector((x*0.25,y*0.25,0)))*0.12*min(1,abs(y)/6) + d*d*0.006*(1+noise.noise(Vector((x*0.06,y*0.06,3))))

from mathutils import Matrix
def pmat(n,stops,scale,stretch=(1,1,1),bump=0.5,bdist=0.03,rough=0.85,haze=True,emit=0.0):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links.new; b=N["Principled BSDF"]
    b.inputs["Roughness"].default_value=rough; b.inputs["Specular IOR Level"].default_value=0.15
    g=N.new("ShaderNodeNewGeometry"); mp=N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=stretch; L(g.outputs["Position"],mp.inputs["Vector"])
    def nz(sc_,det):
        t=N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=sc_; t.inputs["Detail"].default_value=det; t.inputs["Roughness"].default_value=.65; L(mp.outputs[0],t.inputs["Vector"]); return t.outputs["Fac"]
    r=N.new("ShaderNodeValToRGB"); e=r.color_ramp.elements
    e[0].position,e[0].color=stops[0][0],lin(stops[0][1]); e[1].position,e[1].color=stops[-1][0],lin(stops[-1][1])
    for p,c in stops[1:-1]: x=e.new(p); x.color=lin(c)
    L(nz(scale,8),r.inputs[0]); col_=r.outputs[0]
    bp=N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=bump; bp.inputs["Distance"].default_value=bdist; L(nz(scale*7,6),bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"])
    if haze:   # aerial perspective: far things fade to the warm horizon colour
        cd=N.new("ShaderNodeCameraData"); mr=N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=14; mr.inputs["From Max"].default_value=95; mr.inputs["To Max"].default_value=.82; L(cd.outputs["View Distance"],mr.inputs["Value"])
        em=N.new("ShaderNodeEmission"); em.inputs["Color"].default_value=lin("#e9c39c"); mx=N.new("ShaderNodeMixShader"); L(mr.outputs[0],mx.inputs[0]); L(b.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],N["Material Output"].inputs["Surface"])
    L(col_,b.inputs["Base Color"])
    if emit: b.inputs["Emission Color"].default_value=lin("#ffd9b8"); b.inputs["Emission Strength"].default_value=emit
    return m
def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def pathx(y): return -0.35+0.9*math.sin(y*0.16)*smooth(1,8,y)
def height(x,y):
    d=max(0,y-16); n=noise.noise
    h=n(Vector((x*.3,y*.3,0)))*.1+n(Vector((x*1.3,y*1.3,2)))*.025
    h+=d*d*.0022*(1+n(Vector((x*.05,y*.05,3))))
    off=abs(x-pathx(y))
    for rx in (.42,-.42): h-=.035*math.exp(-((x-pathx(y)-rx)/.1)**2)
    return h*smooth(.2,1.2,abs(y)+.3*off)
# ground with painted dirt road vs meadow
nx,ny=420,520
def ys(j): t=j/ny; return -6+ t*20+ t**3*70
def xs(i): t=i/nx*2-1; return t*9+t**3*50
vs=[(xs(i),ys(j),height(xs(i),ys(j))) for j in range(ny+1) for i in range(nx+1)]
fs=[(a,a+1,a+nx+2,a+nx+1) for j in range(ny) for i in range(nx) for a in [j*(nx+1)+i]]
dirt=pmat("dirt",[(.35,"#7a4f30"),(.5,"#a9754a"),(.66,"#c99a66")],1.6,bump=.9,bdist=.05)
turf=pmat("turf",[(.36,"#56622a"),(.5,"#7d8434"),(.66,"#b39a4c")],.7,bump=.8,bdist=.06)
g=obj("ground",vs,fs,dirt,smooth=True); g.data.materials.append(turf)
def is_road(x,y): return abs(x-pathx(y))<.95+.35*noise.noise(Vector((x*1.7,y*1.7,9)))
for p in g.data.polygons:
    c=p.center; p.material_index=0 if is_road(c.x,c.y) or ((c.x-1.3)**2+(c.y-2.4)**2<3.5) else 1
def clump(m,n,h0,h1,spread,w):
    v=[];f=[]
    for k in range(n):
        bx,by=random.gauss(0,spread),random.gauss(0,spread); h=random.uniform(h0,h1); a=random.uniform(0,6.28); bend=random.uniform(.15,.55)*h
        dx,dy=math.cos(a)*bend,math.sin(a)*bend; q=len(v)
        v+=[(bx-w,by,0),(bx+w,by,0),(bx+dx*.35+w*.6,by+dy*.35,h*.6),(bx+dx*.35-w*.6,by+dy*.35,h*.6),(bx+dx,by+dy,h)]
        f+=[(q,q+1,q+2,q+3),(q+3,q+2,q+4)]
    me=bpy.data.meshes.new("cl"); me.from_pydata(v,[],f); me.materials.append(m); return me
def inst(me,loc,s=1.0,rz=None):
    o=bpy.data.objects.new("i",me); col.objects.link(o); o.location=loc; o.scale=(s,s,s); o.rotation_euler.z=random.uniform(0,6.28) if rz is None else rz; return o
gm=[pmat("gm%d"%i,[(.4,a),(.6,b)],6,bump=0) for i,(a,b) in enumerate((("#5d6b24","#8a9436"),("#8c8a32","#c4ad52"),("#a98b45","#e0c072")))]
clumps=[clump(random.choice(gm),22,.06,.2,.06,.006) for _ in range(14)]+[clump(gm[2],14,.2,.42,.05,.005) for _ in range(3)]
n_=0
while n_<4200:
    y=-4+random.random()**1.7*30; x=random.uniform(-4-y*.35,4+y*.35)
    if is_road(x,y) and random.random()<.97: continue
    n_+=1; me=random.choice(clumps[:14]) if random.random()<.93 else random.choice(clumps[14:])
    inst(me,(x,y,height(x,y)-.01),random.uniform(.6,1.2))
# flowers
petal=[pmat("pt%d"%i,[(.4,c),(.6,c)],3,bump=0) for i,c in enumerate(("#f2d14a","#f4ece0","#d8603f"))]
fl=[clump(m,9,.05,.11,.09,.018) for m in petal]
for _ in range(90):
    x=random.uniform(-4,4); y=random.uniform(-3.4,9)
    if not is_road(x,y): inst(random.choice(fl),(x,y,height(x,y)))
def rock_me(m,j=.45):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); o_=Vector((random.random()*9,0,0))
    for v in bm.verts: v.co*=1+noise.noise(v.co*1.7+o_)*j
    me=bpy.data.meshes.new("rk"); bm.to_mesh(me); bm.free(); me.materials.append(m); return me
stone=pmat("stone",[(.35,"#5f5048"),(.55,"#93816f"),(.7,"#b7a58e")],5,bump=1,bdist=.04)
rocks=[rock_me(stone) for _ in range(6)]
for _ in range(900):
    y=random.uniform(-3.8,10); x=pathx(y)+random.gauss(0,1.3); s=random.uniform(.008,.03)*(3 if random.random()<.03 else 1)
    o=inst(random.choice(rocks),(x,y,height(x,y)+s*.2),s); o.scale.z=s*.6
wm=[pmat("wd%d"%i,[(.35,a),(.5,b),(.68,c)],9,(3,3,.18),bump=.8,bdist=.012) for i,(a,b,c) in enumerate((("#3f2416","#77482a","#a8734a"),("#4a2c1a","#8a5a35","#bd8a58"),("#35211a","#634030","#8d644a")))]
def plank(c,s,m,rz=0.0,ry=0.0):
    o=box(c,s,m,rz,.012); o.rotation_euler.y=ry; return o
# fence: split posts, three warped rails, nails
for i in range(-10,13):
    x=i*1.35; y=4.3+.2*math.sin(i*.9); z=height(x,y)
    if -.9<x-pathx(y)<.9: pass
    plank((x,y,z+.62),(.16,.16,random.uniform(1.2,1.4)),wm[2],random.uniform(-.4,.4),random.uniform(-.05,.05))
    for zz in (.42,.73,1.04):
        plank((x+.68,y-.09,z+zz+random.uniform(-.04,.04)),(1.46,.05,.11),random.choice(wm),random.uniform(-.03,.03),random.uniform(-.035,.035))
        box((x+.06,y-.125,z+zz),(.02,.02,.02),stone)
# barn built board by board
red=[pmat("rd%d"%i,[(.34,"#4f1d18"),(.48,a),(.7,b)],6,(3,3,.2),bump=.9,bdist=.015) for i,(a,b) in enumerate((("#8f3024","#b04a34"),("#7f2a22","#9c3c2c"),("#9a3a28","#c25c40")))]
trim=pmat("trim",[(.4,"#b9a98c"),(.6,"#ece0c4")],8,(3,3,.3)); dark=pmat("dk",[(.4,"#140d10"),(.6,"#2c1d1c")],3)
shg=[pmat("sh%d"%i,[(.4,a),(.62,b)],7,bump=1) for i,(a,b) in enumerate((("#332f3d","#57516a"),("#3c3440","#665a6c"),("#2c2a36","#4a4658")))]
def barn(cx,cy,w,h,d):
    z0=height(cx,cy)-.15; rise=w*.4; fy=cy-d/2
    box((cx,cy,z0+h/2),(w-.1,d-.1,h),dark)
    bw=.24
    for k in range(int(w/bw)):
        x=cx-w/2+bw/2+k*bw; top=h+rise*(1-abs(x-cx)/(w/2))
        plank((x,fy,z0+top/2),(bw-.025,.06,top-.02),random.choice(red))
        plank((x,fy-.04,z0+top/2),(.035,.03,top-.1),red[1])
    for sg in (-1,1):
        for k in range(int(d/bw)): plank((cx+sg*w/2,fy+bw/2+k*bw,z0+h/2),(.06,bw-.025,h),random.choice(red))
        plank((cx+sg*w/2,fy-.06,z0+h/2),(.16,.08,h),trim)
        ang=math.atan2(rise,w/2); L_=math.hypot(w/2,rise)+.35
        rows=11
        for r_ in range(rows):
            t=(r_+.5)/rows*L_; x=cx+sg*t*math.cos(ang); z=z0+h+rise+.14-t*math.sin(ang)
            for k in range(int((d+.6)/.3)+1):
                o=box((x,fy-.3+k*.3+(r_%2)*.15,z+random.uniform(-.008,.008)),(L_/rows*1.2,.285,.045),random.choice(shg),0,.008); o.rotation_euler.y=sg*(ang-.07)
        e_=plank((cx+sg*w*.25,fy-.34,z0+h+rise*.5+.1),(L_,.07,.14),trim,0,sg*ang)
    dh=h*.74; dw=w*.36
    box((cx,fy-.05,z0+dh/2),(dw,.05,dh),dark)
    for sg in (-1,1):
        lx=cx+sg*(dw*.75)
        for k in range(4): plank((lx-dw*.19+k*dw*.127,fy-.1,z0+dh/2),(dw*.12,.05,dh),random.choice(red))
        for zz in (.12,dh-.12): plank((lx,fy-.14,z0+zz),(dw*.5,.04,.11),trim)
        plank((lx,fy-.145,z0+dh/2),(math.hypot(dw*.5,dh-.24),.035,.09),trim,0,sg*math.atan2(dh-.24,dw*.5))
    plank((cx,fy-.1,z0+dh+.08),(dw*2.1,.08,.12),trim)
    box((cx,fy-.06,z0+h+rise*.3),(.66,.05,.6),dark)
    for dx,dz,sx,sz in ((0,.33,.82,.08),(0,-.33,.82,.08),(-.37,0,.08,.66),(.37,0,.08,.66),(0,0,.05,.6)): box((cx+dx,fy-.12,z0+h+rise*.3+dz),(sx,.06,sz),trim)
barn(-4.3,13.5,4.6,2.9,4.2)
# trees: limbs plus thousands of real leaves
bark=pmat("bark",[(.35,"#2e1d14"),(.55,"#5a3b26"),(.72,"#836045")],7,(3,3,.4),bump=1,bdist=.05)
def limb(a,b,r0,r1):
    a,b=Vector(a),Vector(b); d=b-a; q=d.to_track_quat("Z","Y"); n=10
    v=[a+q@Vector((math.cos(6.283*i/n)*r0,math.sin(6.283*i/n)*r0,0)) for i in range(n)]+[b+q@Vector((math.cos(6.283*i/n)*r1,math.sin(6.283*i/n)*r1,0)) for i in range(n)]
    obj("lb",v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],bark,smooth=True)
lv=[pmat("lf%d"%i,[(.4,a),(.6,b)],2,bump=0) for i,(a,b) in enumerate((("#33501f","#587230"),("#546a22","#8a9436"),("#7d7a24","#c0a13c")))]
def leaves(m):
    v=[];f=[]
    for k in range(330):
        while True:
            p=Vector((random.uniform(-1,1),random.uniform(-1,1),random.uniform(-1,1)))
            if .35<p.length<1: break
        a=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized()*.13; bb=a.orthogonal().normalized()*.065; q=len(v)
        v+=[p+a,p+bb,p-a,p-bb]; f.append((q,q+1,q+2,q+3))
    me=bpy.data.meshes.new("lvs"); me.from_pydata(v,[],f); me.materials.append(m); return me
crowns=[leaves(lv[i%3]) for i in range(5)]
def tree(x,y,s):
    z=height(x,y); top=Vector((x,y,z+1.9*s)); limb((x,y,z-.1),top,.2*s,.11*s)
    for k in range(7):
        e=top+Vector((random.uniform(-1.1,1.1),random.uniform(-.8,.8),random.uniform(.1,1.5)))*s; limb(top,e,.09*s,.03*s)
        inst(random.choice(crowns),e,random.uniform(.55,.85)*s)
for x,y,s in ((4.4,11,1.15),(6.8,17,1.35),(-10,20,1.5),(2.2,26,1.1),(10,27,1.6),(-14,30,1.8),(15,36,1.9),(-6,38,1.6),(6,45,1.7)): tree(x,y,s)
# layered mesas with strata for depth
mesa=pmat("mesa",[(.34,"#7c3f2e"),(.46,"#b0633f"),(.56,"#8f4c35"),(.68,"#cf8a58")],1,(.04,.04,.75),bump=1,bdist=.4)
def butte(cx,cy,R,H):
    n,m_=64,20; v=[];f=[]
    for j in range(m_+1):
        t=j/m_; rr=R*(1.55-.55*smooth(0,.4,t))-R*.12*smooth(.6,1,t)+R*.07*((j//2)%2)
        for i in range(n):
            a=6.283*i/n; k=1+noise.noise(Vector((math.cos(a)*2.3+cx,math.sin(a)*2.3,t*1.5)))*.35+noise.noise(Vector((i*.7,j*.6,cy)))*.05
            v.append((cx+math.cos(a)*rr*k,cy+math.sin(a)*rr*k,H*t))
    for j in range(m_):
        for i in range(n): a=j*n+i; b=j*n+(i+1)%n; f.append((a,b,b+n,a+n))
    f.append(tuple(m_*n+i for i in range(n))); obj("butte",v,f,mesa)
for a in ((-22,70,6,15),(-8,86,4,12),(19,66,7,13),(33,80,9,18),(7,98,5,9)): butte(*a)
# salt mountain: core plus thousands of crystals
salt=pmat("salt",[(.34,"#d3cbd6"),(.5,"#f1ebe4"),(.7,"#fffaf0")],4,bump=1,bdist=.05,rough=.45,emit=.07)
SX,SY,SR,SH=1.35,2.5,1.3,2.25
def cr(t): return SR*(1-t)**1.2+.03
n,m_=72,48; v=[];f=[]
for j in range(m_+1):
    t=j/m_
    for i in range(n):
        a=6.283*i/n; p=Vector((math.cos(a)*cr(t),math.sin(a)*cr(t),SH*t)); k=1+noise.noise(p*2.4)*.14+noise.noise(p*7)*.05
        v.append((SX+p.x*k,SY+p.y*k,p.z-.03))
for j in range(m_):
    for i in range(n): a=j*n+i; b=j*n+(i+1)%n; f.append((a,b,b+n,a+n))
obj("salt",v,f,salt)
cm=bpy.data.meshes.new("cry"); cm.from_pydata([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],[],[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]); cm.materials.append(salt)
for _ in range(2600):
    t=random.random()**1.6; a=random.uniform(0,6.28); r=cr(t)*random.uniform(.93,1.06)+(random.random()**3*.6 if t<.04 else 0)
    o=inst(cm,(SX+math.cos(a)*r,SY+math.sin(a)*r,max(.01,SH*t)),random.uniform(.01,.034)); o.rotation_euler=(random.random()*3,random.random()*3,random.random()*3)
# props: trough, barrel, sacks
for dx,dy,w,d in ((0,-.22,1.3,.06),(0,.22,1.3,.06),(-.66,0,.06,.5),(.66,0,.06,.5)):
    for zz in (.27,.43): plank((-1.6+dx,1.6+dy,zz),(w,d,.15),random.choice(wm))
box((-1.6,1.6,.38),(1.24,.38,.03),mat("water","#3d6f86",rough=.04))
for x in (-2.15,-1.05): plank((x,1.6,.12),(.11,.54,.26),wm[2])
iron=pmat("iron",[(.4,"#242022"),(.6,"#4c4038")],9,rough=.5)
def barrel(x,y):
    z=height(x,y)
    for i in range(16):
        a=6.283*i/16
        for zz,r in ((.14,.25),(.4,.29),(.66,.25)):
            box((x+math.cos(a)*r,y+math.sin(a)*r,z+zz),(.05,.108,.28),wm[i%3],a)
        for zz,r in ((.12,.285),(.68,.285),(.4,.325)): box((x+math.cos(a)*r,y+math.sin(a)*r,z+zz),(.015,.135,.035),iron,a,.004)
    box((x,y,z+.77),(.36,.36,.02),wm[2])
barrel(-2.3,3.2); barrel(2.75,3.3)
# clouds: soft lumpy banks
cl=pmat("cloud",[(.4,"#f3d9c6"),(.6,"#fff3e6")],.25,bump=0,haze=False,emit=.3)
puffs=[rock_me(cl,.3) for _ in range(5)]
for p in puffs:
    for q in p.polygons: q.use_smooth=True
for cx,cy,cz in ((-20,110,33),(14,120,44),(-6,130,56),(34,115,30)):
    for k in range(34):
        u=random.gauss(0,1); o=inst(random.choice(puffs),(cx+u*5.5,cy+random.uniform(-2,2),cz+random.random()*max(.3,2.6-abs(u))),random.uniform(1.2,3)); o.scale.z*=.6; o.visible_shadow=False
# sky: warm horizon to deep blue
wd=bpy.data.worlds.new("w"); sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; bg=nt.nodes["Background"]
tc=nt.nodes.new("ShaderNodeTexCoord"); sp=nt.nodes.new("ShaderNodeSeparateXYZ"); r=nt.nodes.new("ShaderNodeValToRGB"); e=r.color_ramp.elements
e[0].position=0.0; e[0].color=lin("#f2c795"); e[1].position=0.6; e[1].color=lin("#22569c")
for p_,c_ in ((.09,"#e9d3bc"),(.2,"#8dbbd8"),(.36,"#4d8cc4")): x=e.new(p_); x.color=lin(c_)
nt.links.new(tc.outputs["Generated"],sp.inputs[0]); nt.links.new(sp.outputs["Z"],r.inputs[0]); nt.links.new(r.outputs[0],bg.inputs["Color"]); bg.inputs["Strength"].default_value=.8
def sun(n,d,en,colr,ang):
    l=bpy.data.lights.new(n,"SUN"); l.energy=en; l.color=colr; l.angle=math.radians(ang)
    o=bpy.data.objects.new(n,l); col.objects.link(o); o.rotation_euler=Vector(d).to_track_quat("Z","Y").to_euler(); return o
KD=Vector((-0.68,-0.52,0.46)).normalized()
sun("key",KD,5.2,(1,.84,.62),1.5); sun("fill",(.7,-.4,.4),.55,(.55,.66,1),60)
sun("rim",(.75,.55,.45),1.8,(1,.72,.48),3)
key=bpy.data.objects.new("key_e",None); col.objects.link(key); key.location=KD*60
cam=bpy.data.cameras.new("c"); cam.lens=39; cam.sensor_fit="VERTICAL"; cam.sensor_height=36
co=bpy.data.objects.new("c",cam); col.objects.link(co); sc.camera=co
co.location=(0,-5.2,1.65); co.rotation_euler=(Vector((0,0,1.22))-co.location).to_track_quat("-Z","Y").to_euler()
cam.dof.use_dof=True; cam.dof.focus_distance=5.2; cam.dof.aperture_fstop=2.4
bpy.context.view_layer.update()
def mk(n,role,h,pos,seed): return TR.Toon(n,role,h,key,co,seed=seed,root=lambda f,p=Vector(pos):p)
he=mk("he","he",1.9,(-.42,0,0),3)
h1=mk("h1","hand1",1.72,(-1.35,2.7,0),11)
h2=mk("h2","hand2",1.72,(.15,3.2,0),23)
he.key(1,aRx=1.8,aRy=4.5,aLx=-1.35,aLy=2.6,eo=1.0,mo_open=.55,mo_smile=.9,mo_teeth=1,brow_lift=.6,look=.3,tilt=-5,lean=4)
h1.key(1,aLx=-1.2,aLy=4.9,aRx=1.2,aRy=4.9,eo=1.2,mo_open=.8,mo_smile=-.3,brow_lift=1)
h2.key(1,eo=.6,brow=.7,mo_smile=-.4,mo_open=.05,look=-.6)
T=[he,h1,h2]
for t in T: t.solve([1])
F=TR.paint_faces(T,[1],python=sys.executable)
for t in T: t.pose(1,F[(t.name,1)])
sc.render.engine="CYCLES"; c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=False; c.use_denoising=True; c.seed=0; c.transparent_max_bounces=32
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=pct
sc.view_settings.view_transform="Standard"
sc.render.filepath=os.path.abspath(sys.argv[3]); bpy.ops.render.render(write_still=True)
