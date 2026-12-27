import bpy, os, sys, math, random
import numpy as np
from mathutils import Vector, Matrix, noise
HERE=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
S0=os.path.join(HERE,"kit/rick-match/stories/01-salted-cows"); sys.path[:0]=[os.path.join(S0,"rig"),S0,os.path.join(S0,"../../kit2")]
import toonrig as TR
random.seed(11); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection; lin=TR.hexlin
k=open(os.path.join(HERE,"kabayan3d.py")).read()
def cut(a,b): i=k.index(a); return k[i:k.index(b,i)]
src=open(os.path.join(HERE,"scene.py")).read()
i=src.index("def mat("); exec(src[i:src.index("ink=TR.ink_mat()",i)])
i=src.index("def obj("); exec(src[i:src.index("def height(",i)])
def height(x,y): return 0.0
def ball(c,r,m,sq=(1,1,1),parent=None,sub=3,j=0):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r)
    for v in bm.verts: v.co*=1+j*noise.noise(v.co*2.5/r+Vector(c))
    me=bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new("b",me); col.objects.link(o); o.location=c; o.scale=sq; o.parent=parent; return o
def IMG(n,data=False): return bpy.data.images.load(os.path.join(HERE,"tex",n),check_existing=not data)
exec(cut("def photo(","W=lambda n,c:"))
P=lambda n,t,s,c,g=1.0,b=.8: photo(n,t+"_color.jpg",t+"_color.jpg",s,c,.8,b,gain=g)
soil=P("soil","soil",.6,"#e0a070",1.25); roof=P("roof","roof",.8,"#ffa070",3.2,1); wood=P("wood","wood",1.0,"#e0b080",2.6); brick=P("brick","brick",.9,"#ffffff",1.1); lawn=P("lawn","grass",.45,"#d8ff90",1.35)
plaster=mat("pl","#f3e6c4","#e8d6ae",3,.85); plaster2=mat("pl2","#f6f2ea","#e6ddd0",3,.85); green=mat("gr","#2f8a50","#27764a",6,.5); glass=mat("gl","#30506a",rough=.08)
bamboo=mat("bm","#d9b45c","#a9842e",14,.45); white=mat("wht","#fbf7ee",rough=.4); dark=mat("dk","#2a1810"); yellow=mat("ylw","#ffc400","#ff9a00",20,.5); orange=mat("or","#ff6a00","#e84a00",20,.5)
thatch=mat("th","#c49a4c","#8a6a32",11); wm=[wood,wood,wood]
leafs=[mat("lf%d"%i,a,b,5,.45) for i,(a,b) in enumerate((("#2f8a1c","#5cb82a"),("#3c9a20","#86cc34"),("#227018","#48a024")))]
water=mat("wa","#4a7a40",rough=.04)
# ---- real CC0 models (Poly Haven) as instance libraries
def lib(name):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE,"assets",name,name+".gltf"))
    new=[o for o in bpy.data.objects if o not in old]; bpy.context.view_layer.update(); out=[]
    for o in new:
        if o.type!="MESH": continue
        me=o.data.copy(); me.transform(o.matrix_world)
        xs=[v.co.x for v in me.vertices]; ys=[v.co.y for v in me.vertices]; zs=[v.co.z for v in me.vertices]
        me.transform(Matrix.Translation((-(min(xs)+max(xs))/2,-(min(ys)+max(ys))/2,-min(zs)))); out.append((me,max(zs)-min(zs)))
    for o in new: bpy.data.objects.remove(o)
    return out
def put(L,x,y,h=None,s=1.0,z=0.0):
    me,mh=random.choice(L); return inst(me,(x,y,z),s if h is None else h/mh)
G1=lib("grass_medium_01"); G2=lib("grass_medium_02"); GB=lib("grass_bermuda_01"); S2=lib("shrub_02"); S3=lib("shrub_03"); FE=lib("fern_02"); CA=lib("calathea_orbifolia_01")
PE=lib("periwinkle_plant"); CE=lib("celandine_01"); NE=lib("nettle_plant"); PA=lib("pachira_aquatica_01"); TREE=lib("island_tree_02"); WE=lib("weed_plant_02"); BK=lib("wooden_bucket_01"); PT=lib("potted_plant_01"); SR=lib("shrub_sorrel_01")
# ---- ground
def quad(x0,x1,y0,y1,z,m): obj("q",[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],m)
quad(-30,30,-12,9,0,soil); quad(-60,60,9,120,-.05,water); quad(-30,-4.6,-2,9,.004,lawn); quad(4.6,30,-2,9,.004,lawn)
def clump(m,n,h0,h1,sp,w):
    v=[];f=[]
    for j in range(n):
        bx,by=random.gauss(0,sp),random.gauss(0,sp); h=random.uniform(h0,h1); a=random.random()*6.28; dx,dy=math.cos(a)*h*.35,math.sin(a)*h*.35; q=len(v)
        v+=[(bx-w,by,0),(bx+w,by,0),(bx+dx*.4,by+dy*.4,h*.7),(bx+dx,by+dy,h)]; f+=[(q,q+1,q+2),(q+2,q+1,q+3)]
    me=bpy.data.meshes.new("c"); me.from_pydata(v,[],f); me.materials.append(m); return me
def inst(me,p,s=1.0):
    o=bpy.data.objects.new("i",me); col.objects.link(o); o.location=p; o.scale=(s,)*3; o.rotation_euler.z=random.random()*6.28; return o
tuft=[clump(leafs[i%3],18,.07,.2,.06,.008) for i in range(9)]; rice=[clump(leafs[1],26,.3,.6,.09,.012) for _ in range(4)]
def pathd(x,y): return abs(x-.12*math.sin(y*.8))-(.75+.25*noise.noise(Vector((x*2,y*2,0))))
n_=0
while n_<4200:
    x=random.gauss(0,2.8); y=random.uniform(-4.2,9)
    d=pathd(x,y)
    if d<0 and random.random()<.985: continue
    n_+=1
    if d<.35 or y<-1.6: put(GB,x,y,s=random.uniform(1.0,2.2))
    else: put(G2 if random.random()<.5 else G1,x,y,s=random.uniform(.55,1.15))
for _ in range(260):
    x=random.choice((-1,1))*random.uniform(2.6,9); y=random.uniform(-1,9); put(WE if random.random()<.6 else SR,x,y,s=random.uniform(1,2))
for i in range(130):
    for j in range(62):
        x=-26+i*.4+random.uniform(-.07,.07); y=9.4+j*.55+random.uniform(-.07,.07)
        if j%14<13: inst(random.choice(rice),(x,y,-.05),random.uniform(.8,1.1))
# ---- houses with clay tile roofs
def house(cx,cy,w,d,h,wall,rz=0):
    old=set(col.objects)
    box((0,0,h/2),(w,d,h),wall); box((0,0,.14),(w+.1,d+.1,.3),brick)
    rise=w*.28
    for g in (-1,1):
        L=math.hypot(w/2+.4,rise); a=math.atan2(rise,w/2+.4)
        o=box((g*(w/4+.2),-.1,h+rise/2+.02),(L,d+.7,.09),roof); o.rotation_euler.y=g*a
        for j in range(int((d+.7)/.19)):
            limb_=box((g*(w/4+.2),-.1-(d+.7)/2+j*.19+.09,h+rise/2+.085),(L,.09,.06),roof); limb_.rotation_euler.y=g*a
    obj("gb",[(-w/2,-d/2,h),(w/2,-d/2,h),(0,-d/2,h+rise*.9)],[(0,1,2)],wall)
    box((0,-.1,h+rise+.09),(.2,d+.75,.12),roof)
    box((-w*.2,-d/2-.02,.95),(.75,.07,1.75),green); ball((-w*.2+.25,-d/2-.08,.95),.035,yellow,sub=2)
    for x in (w*.22,):
        box((x,-d/2-.02,1.35),(1.05,.06,.8),white); box((x,-d/2-.05,1.35),(.93,.05,.68),glass)
        for dx in (-.24,0,.24): box((x+dx,-d/2-.085,1.35),(.035,.03,.68),white)
    e=bpy.data.objects.new("h",None); col.objects.link(e)
    for o in set(col.objects)-old-{e}: o.parent=e
    e.location=(cx,cy,0); e.rotation_euler.z=rz
house(-3.1,6.6,3.0,2.8,1.9,plaster,.5); house(3.4,7.0,3.0,2.8,1.8,plaster2,-.55); house(-8,7.5,3,2.6,2,plaster2,.3); house(9,8,3,2.6,2,plaster,-.4)
for x0,x1,y in ((-6,-1.9,3.0),(2.3,7,4.4)):
    n=int((x1-x0)/.17)
    for i in range(n+1): box((x0+i*.17,y,.42),(.035,.035,.84),green); ball((x0+i*.17,y,.86),.03,green,sub=1)
    for z in (.2,.68): box(((x0+x1)/2,y,z),(x1-x0,.03,.035),green)
# ---- palms, banana, round trees, far hills
def tube(a,b,r0,r1,m,n=10):
    a,b=Vector(a),Vector(b); q=(b-a).to_track_quat("Z","Y")
    v=[p+q@Vector((math.cos(6.283*i/n)*r,math.sin(6.283*i/n)*r,0)) for p,r in ((a,r0),(b,r1)) for i in range(n)]
    obj("t",v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m,smooth=True)
def palm(x,y,h,lean):
    prev=Vector((x,y,0))
    for i in range(1,15):
        t=i/14; p=Vector((x+lean*t*t,y,h*t)); tube(prev,p,.17-.06*t+.018,.17-.06*t,wood); prev=p
    top=prev
    for j in range(11):
        a=j*.571+random.random()*.2; d=Vector((math.cos(a),math.sin(a),0)); side=Vector((-d.y,d.x,0)); q=top
        L=random.uniform(2.0,2.6); up=random.uniform(.6,1.3)
        for i in range(1,19):
            t=i/18; p=top+d*L*t+Vector((0,0,up*t-1.7*t*t)); tube(q,p,.02,.016,leafs[0],5)
            ll=.6*math.sin(math.pi*(t*.85+.08))
            for g in (-1,1): obj("lf",[q,p,p+side*g*ll+d*ll*.45+Vector((0,0,-ll*.45))],[(0,1,2)],leafs[j%3])
            q=p
    for j in range(6): ball((top.x+math.cos(j)*.2,top.y+math.sin(j)*.2,h-.2),.15,leafs[2],(1,1,1.2))
for x,y,h,l in ((-2.0,8.2,5.2,.7),(5.8,8.6,5.8,-.8),(-6.5,6,4.8,.5),(1.6,12,4.6,.5),(8,13,6,-.4),(-11,12,6,.6)): palm(x,y,h,l)
def crown(x,y,z,r):
    tube((x,y,0),(x,y,z),.12,.08,wood)
    for _ in range(9):
        p=(x+random.uniform(-r,r)*.7,y+random.uniform(-r,r)*.5,z+random.uniform(-.2,r))
        ball(p,r*.5,leafs[random.randrange(3)],j=.0,sub=2)
        for _ in range(70):
            d=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized()
            inst(tuft[random.randrange(9)],Vector(p)+d*r*.5,.8).rotation_euler=d.to_track_quat("Z","Y").to_euler()
for x in range(-30,31,4): put(TREE,x+random.uniform(-1.5,1.5),43+random.uniform(-3,3),h=random.uniform(3.5,5.5))
for x,y,h in ((-6.2,7.2,4.2),(6.8,8.4,4.6),(-10,5,3.6),(11,6,4)): put(TREE,x,y,h=h)
for _ in range(46):
    x=random.choice((-1,1))*random.uniform(1.9,8); y=random.uniform(3.6,8.5) if abs(x)<5 else random.uniform(0,8.5); put(S2,x,y,h=random.uniform(.5,1.2))
for x,y in ((-2.3,3.3),(2.5,4.3),(-4.4,2.9),(4.9,3.8),(-1.9,4.8),(1.8,5.2)): put(PA,x,y,h=random.uniform(1.0,1.5))
for _ in range(30): put(FE,random.choice((-1,1))*random.uniform(2.2,4.5),random.uniform(-.8,3),s=random.uniform(.7,1.1))
hill=mat("hl","#4f8a78","#6aa68a",.08,.9)
for x,r,h in ((-35,26,11),(12,34,16),(48,24,9)): ball((x,110,-1),r,hill,(1.4,1,h/r),j=.12,sub=5)
def banana(x,y,s):
    tube((x,y,0),(x,y,1.3*s),.1*s,.06*s,leafs[2])
    for j in range(8):
        a=j*.8+random.random(); v=[];f=[]
        for i in range(12):
            t=i/11; L=1.3*s*t; w=.28*s*math.sin(math.pi*min(.96,t+.06)); px,py=math.cos(a)*L,math.sin(a)*L; z=1.3*s+1.1*s*t-1.2*s*t*t
            v+=[(x+px-math.sin(a)*w,y+py+math.cos(a)*w,z-.05),(x+px,y+py,z),(x+px+math.sin(a)*w,y+py-math.cos(a)*w,z-.05)]
        for i in range(11): q=i*3; f+=[(q,q+1,q+4,q+3),(q+1,q+2,q+5,q+4)]
        obj("bl",v,f,leafs[j%2],smooth=True)
banana(-3.4,2.4,.95); banana(4.0,2.8,1.05)
# ---- chili beds bordered by marigolds
chili=mat("cb","#e8180c",rough=.2)
def plant(x,y,s):
    put(CA if random.random()<.5 else NE,x,y,h=.55*s)
    for _ in range(7):
        p=(x+random.gauss(0,.06),y-.08+random.gauss(0,.04),random.uniform(.15,.4)*s); tube(p,(p[0]+.02,p[1],p[2]-.1*s),.016*s,.003,chili,8)
def marigold(x,y,s):
    put(PE,x,y,h=.4*s)
    if random.random()<.5: put(CE,x+random.uniform(-.08,.08),y-.08,s=1.0)
for bx0 in (-2.55,1.15):
    box((bx0+.7,.9,.05),(1.7,3.4,.1),soil)
    for i in range(3):
        for j in range(5): plant(bx0+.25+i*.45,-.45+j*.65,random.uniform(.85,1.1))
    for j in range(22): marigold(bx0-.18,-.8+j*.155,1.1); marigold(bx0+1.58,-.8+j*.155,1.1)
    for i in range(11): marigold(bx0-.1+i*.16,-.85,1.15)
for i in range(3): marigold(-.75+i*.17,-.55+random.uniform(-.05,.05),1.1)
# ---- props
box((.95,-.35,.45),(.05,.05,.9),bamboo); box((.95,-.38,.82),(.78,.04,.34),wood)
cu=bpy.data.curves.new("t","FONT"); cu.body="BUNGA\nJUGA DITANAM?"; cu.size=.093; cu.align_x="CENTER"; cu.align_y="CENTER"; cu.extrude=.004; cu.materials.append(white)
t=bpy.data.objects.new("t",cu); col.objects.link(t); t.location=(.95,-.41,.82); t.rotation_euler=(math.pi/2,0,0)
put(PT,-1.25,-.9,h=.55); put(BK,.95,-1.15,h=.34)
for _ in range(34): put(CA if random.random()<.3 else FE,random.choice((-1,1))*random.uniform(1.25,1.9),random.uniform(-3.2,-1.4),s=random.uniform(.5,.9))
# ---- characters: kit faces on our 3D rig
ew=white
i=k.index("# ================= 3D RIGGED CHARACTERS"); seg=k[i:k.index("import toonparts as TP",i)]; exec(seg.replace("md.thickness=.012","md.thickness=.02"))
import toonparts as TP
for role in ("kabayan","ibu"): TP.parts(role)
_cam=bpy.data.objects.new("tc",bpy.data.cameras.new("tc")); col.objects.link(_cam); _key=emp(loc=(-30,-30,30))
def face(n,role,**kw):
    old=set(col.objects); t_=TR.Toon(n,role,1.7,_key,_cam,seed=3,root=lambda f: Vector((0,0,0)))
    for o in set(col.objects)-old: o.hide_render=True
    t_.key(1,**kw); t_.solve([1]); return TR.paint_faces([t_],[1],python=sys.executable)[(n,1)]
def egg(c,shirt,pants):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1)
    for v in bm.verts:
        z=v.co.z; k=1.0-.2*max(0,z)**1.5+.04*max(0,-z); v.co=Vector((v.co.x*.33*k,v.co.y*.27*k,z*.39))
    me=bpy.data.meshes.new("egg"); bm.to_mesh(me); bm.free(); me.materials.append(shirt); me.materials.append(pants); me.materials.append(ink)
    for p in me.polygons: p.use_smooth=True; p.material_index=1 if p.center.z<-.1 else 0
    o=bpy.data.objects.new("egg",me); col.objects.link(o); o.parent=c.torso; o.location=(0,0,.11)
    md=o.modifiers.new("ink","SOLIDIFY"); md.thickness=.018; md.offset=1; md.use_flip_normals=True; md.material_offset=2; md.use_rim=False
    return o
def person(shirt,pants,head,who,pos,yaw,arms,scale,**expr):
    c=Char(shirt,pants,False,head,0); c.tx.image=bpy.data.images.load(face(who,"kabayan",**expr))
    for kk,v in {**dict(aLx=-1.1,aRx=1.1,aLy=3,aRy=3,eo=1,mo_smile=0),**arms}.items(): c.key(0,**{kk:v})
    c.solve([0]); c.pose(0,pos,yaw,0,0); c.root.scale=(scale,)*3; c.head.scale=(1.36,)*3
    for o in list(c.torso.children)+list(c.pelvis.children):
        if o.type=="MESH" and o.name.split(".")[0] in ("lt","b"): o.hide_render=True
    egg(c,shirt,pants)
    for tube_,hand in c.arm: hand.data.materials[0]=white; hand.scale=(1.45,)*3
    return c
hero=person(cloth("s1","#2a86d8","#bfe4ff",13),cloth("p1","#1d2c48","#263a5c",5),"peci","hero",(-.22,-1.2,0),.12,dict(aRx=1.0,aRy=3.6,fR=1,aLx=-1.75,aLy=2.7),1.05,eo=.6,mo_smile=.6,brow=0)
pak=person(cloth("s2","#f2e6b0","#4f9a50",9),cloth("p2","#6b3f20","#7a4a28",5),"caping","pak",(.72,.5,0),-.3,dict(aLx=-2.2,aLy=4.1,aRx=1.75,aRy=2.7,fL=1,fR=1),1.05,eo=.9,mo_smile=1,mo_open=.8,mo_teeth=1)
ball((.12,-1.52,1.02),.08,yellow,(1,1,.6))
for j in range(11): a=j*.571; ball((.12+math.cos(a)*.085,-1.52,1.02+math.sin(a)*.06),.042,orange,sub=2)
# ---- chickens and butterflies
for x,y in ((1.55,-1.3),(-1.7,-.2)):
    body=mat("ck%d"%int(x*9+40),"#b85a22","#e8a050",9)
    ball((x,y,.2),.13,body,(1.3,1,1)); ball((x-.17,y,.33),.07,body); ball((x-.25,y,.32),.028,yellow,sub=2); ball((x-.17,y,.41),.03,chili,sub=2)
    for d in (-.05,.05): box((x,y+d,.04),(.018,.018,.12),yellow)
for x,y,z in ((-.9,-.4,1.15),(.5,-.7,1.75),(1.2,.3,1.35),(-.55,.6,2.05)):
    m=yellow if x<0 else white
    for g in (-1,1): ball((x+g*.04,y,z),.045,m,(1,.2,.7),sub=2)
# ---- sky with clouds, sun, camera
wd=bpy.data.worlds.new("w"); sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; N=nt.nodes; L=nt.links.new; bg=N["Background"]
tc=N.new("ShaderNodeTexCoord"); sp=N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"],sp.inputs[0])
rp=N.new("ShaderNodeValToRGB"); e=rp.color_ramp.elements; e[0].color=lin("#dff2ff"); e[1].position=.45; e[1].color=lin("#1a6fd0"); m_=e.new(.12); m_.color=lin("#8fccf5"); L(sp.outputs["Z"],rp.inputs[0])
mp=N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1,1,3.2); L(tc.outputs["Generated"],mp.inputs["Vector"])
nz=N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=4.2; nz.inputs["Detail"].default_value=12; nz.inputs["Roughness"].default_value=.62; L(mp.outputs[0],nz.inputs["Vector"])
cr=N.new("ShaderNodeValToRGB"); c_=cr.color_ramp.elements; c_[0].position=.5; c_[1].position=.66; L(nz.outputs["Fac"],cr.inputs[0])
mx=N.new("ShaderNodeMix"); mx.data_type="RGBA"; L(cr.outputs["Color"],mx.inputs[0]); L(rp.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(1,1,1,1); L(mx.outputs[2],bg.inputs["Color"]); bg.inputs["Strength"].default_value=.95
def sun(d,en,c,ang):
    l=bpy.data.lights.new("s","SUN"); l.energy=en; l.color=lin(c)[:3]; l.angle=math.radians(ang); o=bpy.data.objects.new("s",l); col.objects.link(o); o.rotation_euler=Vector(d).to_track_quat("Z","Y").to_euler()
sun((-.55,-.6,.6),4.2,"#ffedcc",1.2); sun((.7,.3,.45),1.6,"#ffd090",3); sun((0,-1,.2),.5,"#cfe0ff",20)
cam=bpy.data.cameras.new("c"); cam.lens=33; cam.sensor_fit="VERTICAL"; cam.sensor_height=36; cam.dof.use_dof=True; cam.dof.aperture_fstop=1.4
co=bpy.data.objects.new("c",cam); col.objects.link(co); sc.camera=co; co.location=(0,-5.0,1.5); aim=Vector((0,0,1.25)); co.rotation_euler=(aim-co.location).to_track_quat("-Z","Y").to_euler(); cam.dof.focus_distance=(Vector((0,-1.1,1.1))-co.location).length
sc.render.engine="CYCLES"; c=sc.cycles; c.samples=int(sys.argv[2]); c.use_denoising=True; c.max_bounces=6
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=int(sys.argv[1])
sc.view_settings.view_transform="Standard"; sc.view_settings.exposure=-.12
sc.render.filepath=os.path.abspath(sys.argv[3]); bpy.ops.render.render(write_still=True)
