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
H="../hd/"
soil=P("soil",H+"tanah",.45,"#ffffff",1.25,1); roof=P("roof",H+"genteng",.75,"#ffffff",1.25,1); wood=P("wood",H+"kayu",.9,"#ffffff",1.3); brick=P("brick",H+"bata",.8,"#ffffff",1.1); lawn=P("lawn",H+"rumput",.45,"#ffffff",1.4); bark=P("bark",H+"kulit",1.6,"#d8b894",1.6,1)
plaster=P("pl",H+"tembok",.5,"#ffe9b8",1.15,.6); plaster2=P("pl2",H+"tembok",.5,"#ffffff",1.15,.6); green=mat("gr","#2f8a50","#27764a",6,.5); glass=mat("gl","#30506a",rough=.08)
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
for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt=m.node_tree; b=nt.nodes.get("Principled BSDF")
    if not b or not b.inputs["Base Color"].links or any(t in m.name for t in ("rock","bucket","pot")): continue
    src=b.inputs["Base Color"].links[0].from_socket
    if src.node.type!="TEX_IMAGE": continue
    h=nt.nodes.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value=1.25; h.inputs["Value"].default_value=2.1; nt.links.new(src,h.inputs["Color"])
    nt.links.new(h.outputs[0],b.inputs["Base Color"]); nt.links.new(h.outputs[0],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=.34
# ---- ground
def quad(x0,x1,y0,y1,z,m): obj("q",[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],m)
g=bpy.data.materials.new("tanahrumput"); g.use_nodes=True; nt=g.node_tree; N=nt.nodes; L=nt.links.new; b=N["Principled BSDF"]; b.inputs["Roughness"].default_value=.92; b.inputs["Specular IOR Level"].default_value=.15
ge=N.new("ShaderNodeNewGeometry")
def tx(name,sc_,data=False):
    mp=N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(sc_,)*3; L(ge.outputs["Position"],mp.inputs["Vector"]); t=N.new("ShaderNodeTexImage"); t.image=IMG("../hd/"+name,data); L(mp.outputs[0],t.inputs["Vector"]); return t.outputs["Color"]
def math_(op,a,b_=None):
    n=N.new("ShaderNodeMath"); n.operation=op; L(a,n.inputs[0])
    if isinstance(b_,(int,float)): n.inputs[1].default_value=b_
    elif b_ is not None: L(b_,n.inputs[1])
    return n.outputs[0]
sp=N.new("ShaderNodeSeparateXYZ"); L(ge.outputs["Position"],sp.inputs[0]); nz=N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=1.3; nz.inputs["Detail"].default_value=8; L(ge.outputs["Position"],nz.inputs["Vector"])
d=math_("ADD",math_("ABSOLUTE",sp.outputs["X"]),math_("MULTIPLY",nz.outputs["Fac"],1.8))
mr=N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=1.7; mr.inputs["From Max"].default_value=2.25; L(d,mr.inputs["Value"])
def mix(a,b_):
    m=N.new("ShaderNodeMix"); m.data_type="RGBA"; L(mr.outputs[0],m.inputs[0]); L(a,m.inputs[6]); L(b_,m.inputs[7]); return m.outputs[2]
vm=N.new("ShaderNodeVectorMath"); vm.operation="MULTIPLY"; L(mix(tx("tanah_color.jpg",.42),tx("rumput_color.jpg",.5)),vm.inputs[0]); vm.inputs[1].default_value=(1.85,1.65,1.4); L(vm.outputs[0],b.inputs["Base Color"])
nm=N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value=1.3; L(mix(tx("tanah_normal.jpg",.42,True),tx("rumput_normal.jpg",.5,True)),nm.inputs["Color"]); L(nm.outputs[0],b.inputs["Normal"])
quad(-30,30,-12,11,0,g)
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
while n_<6500:
    x=random.gauss(0,2.8); y=random.uniform(-4.2,9)
    d=pathd(x,y)
    if d<0: continue
    n_+=1
    if d<.35 or y<-1.6: put(GB,x,y,s=random.uniform(1.0,2.2))
    else: put(G2 if random.random()<.5 else G1,x,y,s=random.uniform(.55,1.15))
for _ in range(260):
    x=random.choice((-1,1))*random.uniform(2.6,9); y=random.uniform(-1,9); put(WE if random.random()<.6 else SR,x,y,s=random.uniform(1,2))
def tube(a,b,r0,r1,m,n=10):
    a,b=Vector(a),Vector(b); q=(b-a).to_track_quat("Z","Y")
    v=[p+q@Vector((math.cos(6.283*i/n)*r,math.sin(6.283*i/n)*r,0)) for p,r in ((a,r0),(b,r1)) for i in range(n)]
    obj("t",v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m,smooth=True)
def foto(path,w,pos,glow=1.0,lit=False,mirror=False,shadow=True):
    im=bpy.data.images.load(os.path.join(HERE,path)); h=w*im.size[1]/im.size[0]
    o=obj("f",[(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)],[(0,1,2,3)],white)
    uv=o.data.uv_layers.new()
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=(1-c[0],c[1]) if mirror else c
    m=bpy.data.materials.new("foto"); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links.new; out=N["Material Output"]; N.remove(N["Principled BSDF"])
    t=N.new("ShaderNodeTexImage"); t.image=im; t.extension="CLIP"
    e=N.new("ShaderNodeEmission"); e.inputs["Strength"].default_value=glow; L(t.outputs["Color"],e.inputs["Color"])
    tr=N.new("ShaderNodeBsdfTransparent"); mx=N.new("ShaderNodeMixShader"); L(t.outputs["Alpha"],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs["Surface"])
    o.data.materials[0]=m; o.location=pos; o.visible_shadow=shadow; return o,h
p,h=foto("foto/potong/desa.png",40,(0,35,1.4-.50*30.0),1.05,shadow=False)
foto("foto/potong/kebun_kelapa.png",11.0,(4.9,12.5,.15),1.35,mirror=True,shadow=False)
foto("foto/potong/kebun_kelapa.png",11.0,(-5.2,13,.15),1.3,shadow=False)
o,h=foto("foto/potong/deret_rumah.png",6.6,(-4.4,9.2,-.25),1.0); o.rotation_euler.z=.2
o,h=foto("foto/potong/deret_rumah.png",6.6,(4.7,10.2,-.25),1.0,mirror=True); o.rotation_euler.z=-.2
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
for role in ("he","hand2"): TP.parts(role)
_cam=bpy.data.objects.new("tc",bpy.data.cameras.new("tc")); col.objects.link(_cam); _key=emp(loc=(-30,-30,30))
def face(n,role,**kw):
    old=set(col.objects); t_=TR.Toon(n,role,1.7,_key,_cam,seed=3,root=lambda f: Vector((0,0,0)))
    for o in set(col.objects)-old: o.hide_render=True
    t_.key(1,**kw); t_.solve([1]); return TR.paint_faces([t_],[1],python=sys.executable)[(n,1)]
def flat(n,c,r=.75): return mat(n,c,None,3,r)
def kit(role,who,pos,yaw,arms,scale,**expr):
    c=Char(dark,dark,False,"peci",0); c.tx.image=bpy.data.images.load(face(who,role,**expr))
    for kk,v in {**dict(aLx=-1.7,aRx=1.7,aLy=3,aRy=3,eo=1,mo_smile=0),**arms}.items(): c.key(0,**{kk:v})
    c.solve([0]); c.pose(0,pos,yaw,0,0); c.root.scale=(scale,)*3; c.head.scale=(1.3,)*3
    for o in list(c.torso.children)+list(c.pelvis.children)+list(c.head.children):
        if o.type=="MESH" and o.name.split(".")[0] in ("lt","b"): o.hide_render=True
    gold=flat("gold"+who,"#f2b822",.3); line=flat("line"+who,"#1a1210")
    def outline(o,t):
        md=o.modifiers.new("ink","SOLIDIFY"); md.thickness=t; md.offset=1; md.use_flip_normals=True; md.material_offset=1; md.use_rim=False; o.data.materials.append(ink); return o
    def body(prof,m): return outline(lathe(c.torso,prof,m,(1.08,.8),40),.014)
    def stick(x,y,z,w,h,m): o=box((x,y,z),(w,.02,h),m); o.parent=c.torso; return o
    def hat(prof,m,sq=(1,1)): return outline(lathe(c.head,prof,m,sq,48),.008)
    if role=="he":
        suit=mat("suit","#f6f3ea","#e9e4d6",30,.45); red=mat("redc","#b81420","#8c0a14",9,.55)
        gold=flat("emas","#ffc21a",.22); gold.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=.85
        body([(-.3,.17),(-.1,.18),(.08,.185),(.3,.22),(.43,.2),(.5,.1)],suit)
        stick(0,-.172,.36,.085,.17,flat("dada","#f0c8a0"))                      # open V neckline
        for g_ in (-1,1):
            stick(g_*.07,-.178,.36,.028,.25,gold).rotation_euler.y=g_*.3        # gold lapels
            o=obj("kerah",[(g_*.03,-.19,.47),(g_*.2,-.15,.62),(g_*.17,-.12,.44)],[(0,1,2)],suit); o.parent=c.torso
            o=obj("tepi",[(g_*.035,-.196,.47),(g_*.2,-.156,.625),(g_*.2,-.156,.595),(g_*.055,-.196,.462)],[(0,1,2,3)],gold); o.parent=c.torso
            for k_ in range(9): ball((g_*.13,-.158,.32-k_*.065),.013,gold,parent=c.torso,sub=2)
        body([(-.13,.192),(-.04,.196)],gold); ball((0,-.172,-.085),.062,gold,(1.25,.45,.85),c.torso)
        ball((0,-.2,-.085),.02,red,parent=c.torso,sub=2)
        o=outline(lathe(c.torso,[(-.34,.3),(.0,.25),(.3,.23),(.45,.19)],red,(1.05,.75),40),.008); o.location.y=.075   # short cape
        for g_ in (-1,1):                                                        # flared trouser cuffs over the stick legs
            o=outline(lathe(c.root,[(.05,.14),(.16,.085),(.34,.052),(.42,.046)],suit,(1,.85),24),.008); o.location=(g_*.11,-.02,0)
            ball((g_*.11,-.135,.12),.018,gold,parent=c.root,sub=2)
        hitam=mat("jambul","#14100e",None,3,.28)
        for p_,r_,sq_ in (((0,.05,.36),.215,(1.08,.9,.72)),((0,-.08,.455),.13,(1.35,1.15,.78)),((.07,-.15,.475),.095,(1.2,1.1,.8)),((-.08,-.11,.445),.085,(1.15,1,.8)),((0,.13,.25),.2,(1.08,.8,.95))):
            ball(p_,r_,hitam,sq_,c.head)
        for g_ in (-1,1): o=box((g_*.212,-.075,.23),(.035,.07,.17),hitam); o.parent=c.head
        for o in list(c.torso.children):
            if o.name.startswith("kerah") or o.name.startswith("tepi"): o.visible_shadow=False
        ball((.3,-.33,.36),.052,flat("mikh","#70757f",.18),parent=c.torso)
        o=lathe(c.torso,[(.2,.018),(.34,.026)],flat("mikg","#181820",.35),n=16); o.location=(.3,-.33,0)
    else:
        batik=cloth("batik","#1f3f66","#d89a3c",11); sarung=cloth("sarung","#6a1e2c","#e8c070",8)
        body([(-.08,.19),(.12,.19),(.3,.205),(.44,.175),(.5,.09)],batik); body([(-.32,.18),(-.08,.196)],sarung)
        for k_ in range(5): ball((0,-.172,.38-k_*.085),.012,white,parent=c.torso,sub=2)
        straw=mat("straw","#d9b45c","#a9842e",60,.7)
        hat([(.36,.4),(.385,.39),(.62,.02)],straw)
    return c
hero=kit("he","hero",(-.22,-1.15,0),.14,dict(aRx=1.15,aRy=3.55,fR=1,aLx=-2.3,aLy=4.3,fL=1),1.12,eo=.75,mo_smile=.8,mo_teeth=1)
pak=kit("hand2","pak",(.68,.4,0),-.3,dict(aLx=-2.3,aLy=4.2,aRx=1.7,aRy=3.0,fL=1),1.08,eo=.9,mo_smile=1,mo_open=.8,mo_teeth=1)

# ---- sky with clouds, sun, camera
wd=bpy.data.worlds.new("w"); sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; N=nt.nodes; L=nt.links.new; bg=N["Background"]
tc=N.new("ShaderNodeTexCoord"); mp=N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(0,0,math.radians(100)); L(tc.outputs["Generated"],mp.inputs["Vector"])
env=N.new("ShaderNodeTexEnvironment"); env.image=IMG("../hd/langit.hdr"); L(mp.outputs[0],env.inputs["Vector"]); L(env.outputs[0],bg.inputs["Color"]); bg.inputs["Strength"].default_value=1.5
def sun(d,en,c,ang):
    l=bpy.data.lights.new("s","SUN"); l.energy=en; l.color=lin(c)[:3]; l.angle=math.radians(ang); o=bpy.data.objects.new("s",l); col.objects.link(o); o.rotation_euler=Vector(d).to_track_quat("Z","Y").to_euler()
sun((-.6,-.55,.55),5.2,"#ffe0ae",1.2); sun((.2,-1,.35),1.1,"#fff2e0",30); sun((.7,.45,.45),2.0,"#ffc878",3)
cam=bpy.data.cameras.new("c"); cam.lens=33; cam.sensor_fit="VERTICAL"; cam.sensor_height=36; cam.dof.use_dof=True; cam.dof.aperture_fstop=2.4
co=bpy.data.objects.new("c",cam); col.objects.link(co); sc.camera=co; co.location=(0,-5.0,1.4); aim=Vector((0,0,1.28)); co.rotation_euler=(aim-co.location).to_track_quat("-Z","Y").to_euler(); cam.dof.focus_distance=(Vector((0,-1.1,1.1))-co.location).length
sc.render.engine="CYCLES"; c=sc.cycles; c.samples=int(sys.argv[2]); c.use_denoising=True; c.max_bounces=6
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=int(sys.argv[1])
sc.view_settings.view_transform="Standard"; sc.view_settings.exposure=.05
sc.render.filepath=os.path.abspath(sys.argv[3]); bpy.ops.render.render(write_still=True)
